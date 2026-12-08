from __future__ import annotations

import ctypes
import os
import sys
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path


PAGE_LINES = 10_000
PAGE_BYTES = 4 * 1024 * 1024
IO_CHUNK_BYTES = 1024 * 1024
RUST_TEXT_STATS_MIN_CHARS = 32 * 1024


class _RustPage(ctypes.Structure):
    _fields_ = [
        ("start", ctypes.c_uint64),
        ("end", ctypes.c_uint64),
        ("newline_count", ctypes.c_uint64),
    ]


class _RustTextStats(ctypes.Structure):
    _fields_ = [
        ("line_count", ctypes.c_uint64),
        ("max_columns", ctypes.c_uint64),
    ]


_RustProgressCallback = ctypes.CFUNCTYPE(
    None,
    ctypes.c_uint64,
    ctypes.c_uint64,
    ctypes.c_void_p,
)


def _load_rust_scanner():
    filename = {
        "nt": "paged_scanner.dll",
        "darwin": "libpaged_scanner.dylib",
    }.get(os.name, "libpaged_scanner.so")
    candidates = []
    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        candidates.append(Path(bundle_dir) / "rust" / filename)
    candidates.append(Path(__file__).resolve().parent / "rust" / "target" / "release" / filename)
    library_path = next((path for path in candidates if path.is_file()), None)
    if library_path is None:
        return None

    scanner = ctypes.CDLL(str(library_path))
    scan = scanner.editor_scan_file
    scan.argtypes = [
        ctypes.c_char_p,
        _RustProgressCallback,
        ctypes.c_void_p,
        ctypes.POINTER(_RustPage),
        ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_size_t),
        ctypes.c_char_p,
        ctypes.c_size_t,
    ]
    scan.restype = ctypes.c_int
    try:
        measure_text = scanner.editor_measure_text
    except AttributeError:
        measure_text = None
    if measure_text is not None:
        measure_text.argtypes = [
            ctypes.c_char_p,
            ctypes.c_size_t,
            ctypes.POINTER(_RustTextStats),
        ]
        measure_text.restype = ctypes.c_int
    return scan, measure_text


_RUST_SCANNER, _RUST_MEASURE_TEXT = _load_rust_scanner() or (None, None)


def _measure_text_stats_python(content):
    return (
        content.count("\n") + 1,
        max((len(line) for line in content.split("\n")), default=0),
    )


def measure_text_stats(content):
    if _RUST_MEASURE_TEXT is None or len(content) < RUST_TEXT_STATS_MIN_CHARS:
        return _measure_text_stats_python(content)
    try:
        encoded_content = content.encode("utf-8")
    except UnicodeEncodeError:
        return _measure_text_stats_python(content)

    stats = _RustTextStats()
    result = _RUST_MEASURE_TEXT(
        encoded_content,
        len(encoded_content),
        ctypes.byref(stats),
    )
    if result:
        raise OSError(f"Rust text statistics failed with code {result}.")
    return stats.line_count, stats.max_columns


@dataclass
class Page:
    start: int
    end: int
    newline_count: int
    replacement_path: str | None = None


@dataclass
class FileLoadResult:
    content: str
    document: PagedTextFile | None
    size: int
    encoding: str


def _next_page_cut(buffer, final=False):
    line_cut = None
    position = -1
    for _ in range(PAGE_LINES):
        position = buffer.find(b"\n", position + 1)
        if position < 0:
            break
    else:
        line_cut = position + 1

    byte_cut = None
    if len(buffer) >= PAGE_BYTES + 4 or (final and len(buffer) >= PAGE_BYTES):
        byte_cut = min(PAGE_BYTES, len(buffer))
        if byte_cut < len(buffer):
            while byte_cut > 0 and buffer[byte_cut] & 0xC0 == 0x80:
                byte_cut -= 1
            if byte_cut > 0 and buffer[byte_cut - 1] == 13 and buffer[byte_cut] == 10:
                byte_cut += 1

    candidates = [cut for cut in (line_cut, byte_cut) if cut]
    return min(candidates) if candidates else None


def _scan_file_python(path, report_progress, size):
    absolute_path = os.path.abspath(path)
    pages = []
    buffer = bytearray()
    buffer_start = 0
    bytes_read = 0

    with open(absolute_path, "rb") as source:
        while True:
            chunk = source.read(IO_CHUNK_BYTES)
            if not chunk:
                break
            buffer.extend(chunk)
            bytes_read += len(chunk)
            while True:
                cut = _next_page_cut(buffer)
                if cut is None:
                    break
                segment = buffer[:cut]
                pages.append(Page(buffer_start, buffer_start + cut, segment.count(b"\n")))
                del buffer[:cut]
                buffer_start += cut
            report_progress(bytes_read, size)

    while True:
        cut = _next_page_cut(buffer, final=True)
        if cut is None:
            break
        segment = buffer[:cut]
        pages.append(Page(buffer_start, buffer_start + cut, segment.count(b"\n")))
        del buffer[:cut]
        buffer_start += cut

    if buffer or not pages:
        pages.append(Page(buffer_start, buffer_start + len(buffer), buffer.count(b"\n")))

    if len(pages) == 1 and size <= PAGE_BYTES:
        with open(absolute_path, "rb") as source:
            raw_content = source.read()
        encoding = "utf-8-sig" if raw_content.startswith(b"\xef\xbb\xbf") else "utf-8"
        content = raw_content.decode("utf-8-sig")
        return FileLoadResult(content, None, size, encoding)

    document = PagedTextFile(absolute_path, pages)
    content = document.read_page(0)
    return FileLoadResult(content, document, size, document.encoding)


def _scan_file_rust(path, report_progress, size):
    capacity = max(1, size // PAGE_LINES + 2)
    pages_buffer = (_RustPage * capacity)()
    page_count = ctypes.c_size_t()
    error_buffer = ctypes.create_string_buffer(1024)

    @_RustProgressCallback
    def progress_callback(bytes_read, total_bytes, _context):
        report_progress(bytes_read, total_bytes)

    try:
        encoded_path = os.path.abspath(path).encode("utf-8")
    except UnicodeEncodeError as error:
        raise OSError(f"Cannot pass this file path to the Rust scanner: {error}") from error
    if b"\x00" in encoded_path:
        raise OSError("File path contains a null character.")

    result = _RUST_SCANNER(
        encoded_path,
        progress_callback,
        None,
        pages_buffer,
        capacity,
        ctypes.byref(page_count),
        error_buffer,
        len(error_buffer),
    )
    if result:
        error_message = error_buffer.value.decode("utf-8", errors="replace")
        raise OSError(error_message or f"Rust scanner failed with code {result}.")

    if page_count.value > capacity:
        raise OSError("Rust scanner returned an invalid page count.")
    pages = [
        Page(page.start, page.end, page.newline_count)
        for page in pages_buffer[: page_count.value]
    ]

    absolute_path = os.path.abspath(path)
    if len(pages) == 1 and size <= PAGE_BYTES:
        with open(absolute_path, "rb") as source:
            raw_content = source.read()
        encoding = "utf-8-sig" if raw_content.startswith(b"\xef\xbb\xbf") else "utf-8"
        content = raw_content.decode("utf-8-sig")
        return FileLoadResult(content, None, size, encoding)

    document = PagedTextFile(absolute_path, pages)
    content = document.read_page(0)
    return FileLoadResult(content, document, size, document.encoding)


def scan_file(path, report_progress):
    absolute_path = os.path.abspath(path)
    initial_stat = os.stat(absolute_path)
    size = initial_stat.st_size
    if _RUST_SCANNER is None or size <= PAGE_BYTES:
        result = _scan_file_python(absolute_path, report_progress, size)
    else:
        result = _scan_file_rust(absolute_path, report_progress, size)

    final_stat = os.stat(absolute_path)
    if (
        final_stat.st_size != initial_stat.st_size
        or final_stat.st_mtime_ns != initial_stat.st_mtime_ns
    ):
        if result.document:
            result.document.close()
        raise OSError("Soubor se změnil během načítání. Zkus ho otevřít znovu.")
    return result


class PagedTextFile:
    def __init__(self, path, pages):
        self.path = os.path.abspath(path)
        self.pages = pages
        with open(self.path, "rb") as source:
            self.has_utf8_bom = source.read(3) == b"\xef\xbb\xbf"
        self.encoding = "utf-8-sig" if self.has_utf8_bom else "utf-8"
        self._update_signature()
        self._temporary_directory = tempfile.TemporaryDirectory(prefix="poznamkovy-editor-")

    def _update_signature(self):
        stat = os.stat(self.path)
        self.source_size = stat.st_size
        self.source_mtime_ns = stat.st_mtime_ns

    def _verify_source_unchanged(self):
        stat = os.stat(self.path)
        if stat.st_size != self.source_size or stat.st_mtime_ns != self.source_mtime_ns:
            raise OSError("Soubor se od otevření změnil. Zavři ho a otevři znovu.")

    def read_page(self, page_index):
        page = self.pages[page_index]
        if page.replacement_path:
            encoding = "utf-8-sig" if page_index == 0 and self.has_utf8_bom else "utf-8"
            with open(page.replacement_path, "r", encoding=encoding, newline="") as source:
                return source.read()

        self._verify_source_unchanged()
        with open(self.path, "rb") as source:
            source.seek(page.start)
            content = source.read(page.end - page.start)
        encoding = "utf-8-sig" if page_index == 0 else "utf-8"
        return content.decode(encoding)

    def replace_page(self, page_index, content):
        page = self.pages[page_index]
        if page.replacement_path is None:
            page.replacement_path = os.path.join(
                self._temporary_directory.name,
                f"{uuid.uuid4().hex}.txt",
            )
        encoding = "utf-8-sig" if page_index == 0 and self.has_utf8_bom else "utf-8"
        with open(page.replacement_path, "w", encoding=encoding, newline="") as replacement:
            replacement.write(content)
        page.newline_count = content.count("\n")

    def estimated_size(self):
        total = 0
        for page in self.pages:
            if page.replacement_path:
                total += os.path.getsize(page.replacement_path)
            else:
                total += page.end - page.start
        return total

    def save_to(self, target_path, report_progress):
        self._verify_source_unchanged()
        target_path = os.path.abspath(target_path)
        target_directory = os.path.dirname(target_path) or os.getcwd()
        descriptor, temporary_path = tempfile.mkstemp(
            prefix=".editor-save-",
            suffix=".tmp",
            dir=target_directory,
        )
        total_size = self.estimated_size()
        bytes_written = 0
        updated_pages = []
        try:
            with os.fdopen(descriptor, "wb") as output, open(self.path, "rb") as original:
                for page in self.pages:
                    page_start = output.tell()
                    if page.replacement_path:
                        with open(page.replacement_path, "rb") as replacement:
                            while True:
                                chunk = replacement.read(IO_CHUNK_BYTES)
                                if not chunk:
                                    break
                                output.write(chunk)
                                bytes_written += len(chunk)
                                report_progress(bytes_written, total_size)
                    else:
                        original.seek(page.start)
                        remaining = page.end - page.start
                        while remaining:
                            chunk = original.read(min(IO_CHUNK_BYTES, remaining))
                            if not chunk:
                                raise OSError("Soubor se během ukládání neočekávaně zkrátil.")
                            output.write(chunk)
                            remaining -= len(chunk)
                            bytes_written += len(chunk)
                            report_progress(bytes_written, total_size)
                    updated_pages.append(
                        Page(page_start, output.tell(), page.newline_count)
                    )
                output.flush()
                os.fsync(output.fileno())

            self._verify_source_unchanged()
            os.replace(temporary_path, target_path)
        except Exception:
            if os.path.exists(temporary_path):
                os.unlink(temporary_path)
            raise

        self.path = target_path
        self.pages = updated_pages
        self._update_signature()
        self._temporary_directory.cleanup()
        self._temporary_directory = tempfile.TemporaryDirectory(prefix="poznamkovy-editor-")
        return self.source_size

    def close(self):
        self._temporary_directory.cleanup()
