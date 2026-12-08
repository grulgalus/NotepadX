import importlib
import shutil
import subprocess
import sys
from pathlib import Path


SOURCE_DIR = Path(__file__).resolve().parent


def ask_permission(prompt):
    while True:
        answer = input(f"{prompt} [y/N]: ").strip().casefold()
        if answer in ("y", "yes"):
            return True
        if answer in ("", "n", "no"):
            return False
        print("Please answer y or n.")


def check_required_python():
    if sys.version_info < (3, 10):
        print("NotepadX requires Python 3.10 or newer.")
        return False
    try:
        import tkinter
    except ImportError:
        print(
            "Tkinter is required but is not available in this Python installation. "
            "Install Python with Tcl/Tk support, then run install.py again."
        )
        return False
    del tkinter
    return True


def install_optional_python_dependencies():
    try:
        importlib.import_module("lupa")
    except ImportError:
        requirements = SOURCE_DIR / "requirements.txt"
        if not requirements.is_file():
            print(
                f"Optional dependency list not found: {requirements}. "
                "Lua plugins will be unavailable; Python plugins still work."
            )
            return True
        if not ask_permission(
            "Lupa is missing. Install Lua support from a prebuilt wheel only? "
            "Source compilation will not be attempted."
        ):
            print("Lua plugins will remain unavailable; Python plugins still work.")
            return True
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--only-binary=:all:",
                "-r",
                str(requirements),
            ],
            cwd=SOURCE_DIR,
            check=False,
        )
        if result.returncode:
            print(
                f"No compatible prebuilt package was installed "
                f"(exit code {result.returncode}); Lua plugins remain "
                "unavailable, but Python plugins still work."
            )
            return True
        importlib.invalidate_caches()
        try:
            importlib.import_module("lupa")
        except ImportError:
            print(
                "Lupa installation completed, but Python still cannot import it. "
                "Lua plugins are unavailable; Python plugins still work."
            )
            return True
        print("Lua plugin support is ready.")
    else:
        print("Lua plugin support is already available.")
    return True


def build_optional_rust_scanner():
    rust_manifest = SOURCE_DIR / "rust" / "Cargo.toml"
    if not rust_manifest.is_file():
        print("Rust scanner source is not present; using the Python fallback.")
        return True
    cargo = shutil.which("cargo")
    if not cargo:
        print("Cargo is unavailable; large-file indexing will use the Python fallback.")
        return True
    if not ask_permission("Build the optional Rust large-file scanner?"):
        print("Rust build skipped; large-file indexing will use the Python fallback.")
        return True
    result = subprocess.run(
        [
            cargo,
            "build",
            "--release",
            "--manifest-path",
            str(rust_manifest),
        ],
        cwd=SOURCE_DIR,
        check=False,
    )
    if result.returncode:
        print(f"Rust scanner build failed with exit code {result.returncode}.")
        return False
    print("Rust large-file scanner is ready.")
    return True


def main():
    if not check_required_python():
        return 1
    if not install_optional_python_dependencies():
        return 1
    if not build_optional_rust_scanner():
        return 1
    print("NotepadX setup checks are complete. No executable was built.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
