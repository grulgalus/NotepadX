use std::ffi::{c_char, c_void, CStr};
use std::fs::File;
use std::io::Read;
use std::path::Path;
use std::ptr;
use std::slice;

const PAGE_LINES: usize = 10_000;
const PAGE_BYTES: usize = 4 * 1024 * 1024;
const IO_CHUNK_BYTES: usize = 1024 * 1024;

#[repr(C)]
#[derive(Clone, Copy)]
pub struct PageRecord {
    start: u64,
    end: u64,
    newline_count: u64,
}

#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct TextStats {
    pub line_count: u64,
    pub max_columns: u64,
}

type ProgressCallback = Option<unsafe extern "C" fn(u64, u64, *mut c_void)>;

fn next_page_cut(buffer: &[u8], final_chunk: bool) -> Option<usize> {
    let line_cut = buffer
        .iter()
        .enumerate()
        .filter(|(_, byte)| **byte == b'\n')
        .nth(PAGE_LINES - 1)
        .map(|(index, _)| index + 1);

    let byte_cut = if buffer.len() >= PAGE_BYTES + 4
        || (final_chunk && buffer.len() >= PAGE_BYTES)
    {
        let mut cut = PAGE_BYTES.min(buffer.len());
        if cut < buffer.len() {
            while cut > 0 && buffer[cut] & 0xC0 == 0x80 {
                cut -= 1;
            }
            if cut > 0 && buffer[cut - 1] == b'\r' && buffer[cut] == b'\n' {
                cut += 1;
            }
        }
        Some(cut)
    } else {
        None
    };

    match (line_cut, byte_cut) {
        (Some(line), Some(bytes)) => Some(line.min(bytes)),
        (Some(line), None) => Some(line),
        (None, Some(bytes)) => Some(bytes),
        (None, None) => None,
    }
}

fn append_page(pages: &mut Vec<PageRecord>, start: u64, bytes: &[u8]) {
    pages.push(PageRecord {
        start,
        end: start + bytes.len() as u64,
        newline_count: bytes.iter().filter(|byte| **byte == b'\n').count() as u64,
    });
}

fn scan(
    path: &Path,
    callback: ProgressCallback,
    context: *mut c_void,
    output: &mut [PageRecord],
) -> Result<usize, String> {
    let mut source = File::open(path).map_err(|error| error.to_string())?;
    let total_bytes = source
        .metadata()
        .map_err(|error| error.to_string())?
        .len();
    let progress_interval =
        (total_bytes / 100 + u64::from(total_bytes % 100 != 0)).max(1);
    let mut next_progress = progress_interval;
    let mut progress_reports = 0usize;
    let mut bytes_read = 0u64;
    let mut buffer = Vec::with_capacity(IO_CHUNK_BYTES + PAGE_BYTES);
    let mut chunk = vec![0u8; IO_CHUNK_BYTES];
    let mut pages = Vec::new();
    let mut buffer_start = 0u64;

    loop {
        let count = source.read(&mut chunk).map_err(|error| error.to_string())?;
        if count == 0 {
            break;
        }
        buffer.extend_from_slice(&chunk[..count]);
        bytes_read += count as u64;

        while let Some(cut) = next_page_cut(&buffer, false) {
            append_page(&mut pages, buffer_start, &buffer[..cut]);
            buffer.drain(..cut);
            buffer_start += cut as u64;
        }

        if (bytes_read >= next_progress || bytes_read == total_bytes)
            && progress_reports < 100
        {
            if let Some(report) = callback {
                unsafe { report(bytes_read, total_bytes, context) };
            }
            progress_reports += 1;
            next_progress = next_progress.saturating_add(progress_interval);
        }
    }

    while let Some(cut) = next_page_cut(&buffer, true) {
        append_page(&mut pages, buffer_start, &buffer[..cut]);
        buffer.drain(..cut);
        buffer_start += cut as u64;
    }
    if !buffer.is_empty() || pages.is_empty() {
        append_page(&mut pages, buffer_start, &buffer);
    }

    if pages.len() > output.len() {
        return Err("Calculated page count exceeded the provided output capacity.".to_owned());
    }
    output[..pages.len()].clone_from_slice(&pages);
    Ok(pages.len())
}

unsafe fn write_error(message: &str, buffer: *mut c_char, capacity: usize) {
    if buffer.is_null() || capacity == 0 {
        return;
    }
    let bytes = message.as_bytes();
    let count = bytes.len().min(capacity - 1);
    ptr::copy_nonoverlapping(bytes.as_ptr(), buffer.cast::<u8>(), count);
    *buffer.add(count) = 0;
}

#[no_mangle]
pub unsafe extern "C" fn editor_measure_text(
    content: *const c_char,
    content_length: usize,
    output: *mut TextStats,
) -> i32 {
    if content.is_null() || output.is_null() {
        return 1;
    }

    let bytes = slice::from_raw_parts(content.cast::<u8>(), content_length);
    let text = match std::str::from_utf8(bytes) {
        Ok(text) => text,
        Err(_) => return 2,
    };

    let mut line_count = 1u64;
    let mut current_columns = 0u64;
    let mut max_columns = 0u64;
    for character in text.chars() {
        if character == '\n' {
            line_count += 1;
            max_columns = max_columns.max(current_columns);
            current_columns = 0;
        } else {
            current_columns += 1;
        }
    }
    max_columns = max_columns.max(current_columns);
    *output = TextStats {
        line_count,
        max_columns,
    };
    0
}

#[no_mangle]
pub unsafe extern "C" fn editor_scan_file(
    path: *const c_char,
    callback: ProgressCallback,
    context: *mut c_void,
    output: *mut PageRecord,
    output_capacity: usize,
    output_count: *mut usize,
    error_buffer: *mut c_char,
    error_capacity: usize,
) -> i32 {
    if path.is_null() || output.is_null() || output_count.is_null() {
        write_error("Invalid null pointer passed to Rust scanner.", error_buffer, error_capacity);
        return 1;
    }

    let path = match CStr::from_ptr(path).to_str() {
        Ok(path) => Path::new(path),
        Err(error) => {
            write_error(&error.to_string(), error_buffer, error_capacity);
            return 2;
        }
    };
    let output = slice::from_raw_parts_mut(output, output_capacity);
    let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
        scan(path, callback, context, output)
    }));
    match result {
        Ok(Ok(count)) => {
            *output_count = count;
            0
        }
        Ok(Err(error)) => {
            write_error(&error, error_buffer, error_capacity);
            3
        }
        Err(_) => {
            write_error(
                "Unexpected panic while indexing the file.",
                error_buffer,
                error_capacity,
            );
            4
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cuts_pages_after_the_line_limit() {
        let buffer = vec![b'\n'; PAGE_LINES + 20];
        assert_eq!(next_page_cut(&buffer, false), Some(PAGE_LINES));
    }

    #[test]
    fn byte_limit_does_not_split_utf8_characters() {
        let mut buffer = vec![b'a'; PAGE_BYTES - 1];
        buffer.extend_from_slice(&[0xF0, 0x9F, 0x99, 0x82, b'x']);
        let cut = next_page_cut(&buffer, false).unwrap();
        assert_eq!(cut, PAGE_BYTES - 1);
        assert_ne!(buffer[cut] & 0xC0, 0x80);
    }

    #[test]
    fn byte_limit_keeps_crlf_together() {
        let mut buffer = vec![b'a'; PAGE_BYTES - 1];
        buffer.extend_from_slice(b"\r\nrest");
        assert_eq!(next_page_cut(&buffer, false), Some(PAGE_BYTES + 1));
    }

    #[test]
    fn measures_lines_and_unicode_columns() {
        let text = "line\n☕😀\n";
        let mut stats = TextStats::default();
        let result = unsafe {
            editor_measure_text(
                text.as_ptr().cast(),
                text.len(),
                &mut stats,
            )
        };
        assert_eq!(result, 0);
        assert_eq!(stats.line_count, 3);
        assert_eq!(stats.max_columns, 4);
    }
}
