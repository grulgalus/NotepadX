import ctypes
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import webbrowser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


APP_VERSION = "0.1.0"
APP_USER_MODEL_ID = "grulgalus.NotepadX"
SW_MINIMIZE = 6
GITHUB_RELEASE_URL = "https://api.github.com/repos/grulgalus/NotepadX/releases/latest"
PYTHON_DOWNLOAD_URL = "https://www.python.org/downloads/windows/"
ROOT_DIR = Path(__file__).resolve().parent
SOURCE_DIR = ROOT_DIR / "Source"
ENTRY_POINT = SOURCE_DIR / "text_editor.py"
PLUGIN_DIR = ROOT_DIR / "Plugins"

MESSAGES = {
    "en": {
        "launching": "Launching NotepadX...",
        "app_version": "NotepadX version: {version}",
        "settings_language": "Interface language: {language} ({code})",
        "settings_file": "Settings file: {path}",
        "settings_error": "Settings warning: {error}",
        "python_setting_invalid": (
            "Configured Python {python} is missing or does not have Tkinter; "
            "ignoring the setting."
        ),
        "python_setting_relaunch": "Using Python configured in settings: {python}.",
        "python_setting_save_failed": (
            "Could not save the selected Python to {path}: {error}"
        ),
        "python_default_relaunch": (
            "Using the newest installed Python with Tkinter: {python}."
        ),
        "python_version": "Python: {version}",
        "python_executable": "Python executable: {path}",
        "source_dir": "Editor source: {path}",
        "plugin_dir": "Plugin folder: {path}",
        "plugin_count": "Found {count} plugins (Python: {python}, Lua: {lua}).",
        "plugin_none": "No Python or Lua plugins found.",
        "plugin_names": "Plugins: {names}",
        "lua_available": "Lua support: available ({runtime})",
        "lua_missing": (
            "Lua support: Lupa is not available in {python}. "
            "Install it for this Python with: {command}"
        ),
        "lua_broken": "Lupa was found but could not be loaded: {error}",
        "lua_relaunch": (
            "Lupa is unavailable in this Python. Relaunching NotepadX with "
            "{python}, where Lua support is available."
        ),
        "tkinter_missing": "Tkinter is required but unavailable in {python}: {error}",
        "tkinter_alternate_prompt": "Tkinter is available in {python}. Use that Python?",
        "tkinter_download_prompt": "Open the official Python download page to install Tkinter?",
        "tkinter_downloaded": "Select Tcl/Tk support in the Python installer, then restart NotepadX.",
        "tkinter_required": "NotepadX cannot start without Tkinter.",
        "interpreter_relaunch": "Relaunching NotepadX with {python}.",
        "lupa_alternate_prompt": "Lupa is available in {python}. Relaunch NotepadX with that Python?",
        "lupa_alternate_retry_prompt": (
            "Lupa could not be installed here. Relaunch with {python}, "
            "where Lua support is available?"
        ),
        "lupa_install_prompt": "Try installing optional Lua support from a prebuilt wheel only? Source compilation will not be attempted.",
        "lupa_install_start": "Looking for a prebuilt Lupa wheel for {python}...",
        "lupa_install_failed": (
            "A compatible Lupa wheel could not be installed (exit code {code}); "
            "source builds are disabled. Python plugins still work; use a Python "
            "with Lupa to enable Lua plugins."
        ),
        "lupa_install_ok": "Lua support is ready.",
        "lupa_continue_without": "Continuing without Lua plugins.",
        "prompt_enter": "Press Enter to open NotepadX, or type q to quit.",
        "prompt_exit": "Press Enter to exit.",
        "minimize_terminal_error": "The saved terminal-minimize setting is invalid.",
        "taskbar_icon_error": "Could not set the NotepadX taskbar identity: {error}",
        "console_minimize_error": "Could not minimize the launcher terminal: {error}",
        "update_checking": "Checking for updates...",
        "update_current": "NotepadX is up to date ({version}).",
        "update_available": "Update available: {latest} (current: {current}) - {url}",
        "update_release": "Latest published release: {latest} - {url}",
        "update_unpublished": "No published GitHub release found yet.",
        "update_failed": "Could not check for updates: {error}",
        "download_failed": "Could not open the Python download page: {error}",
        "rust_available": "Rust scanner: build file found",
        "rust_missing": "Rust scanner: not built; Python fallback will be used",
        "starting": "Starting the editor window...",
        "source_missing": "Editor source was not found: {path}",
        "plugin_error": "Could not read the plugin folder: {error}",
    },
    "cs": {
        "launching": "Spouštím NotepadX...",
        "app_version": "Verze NotepadX: {version}",
        "settings_language": "Jazyk rozhraní: {language} ({code})",
        "settings_file": "Soubor nastavení: {path}",
        "settings_error": "Upozornění k nastavení: {error}",
        "python_setting_invalid": (
            "Nastavený Python {python} chybí nebo nemá Tkinter; "
            "nastavení ignoruji."
        ),
        "python_setting_relaunch": "Používám Python nastavený v settings: {python}.",
        "python_setting_save_failed": (
            "Vybraného Pythonu se nepodařilo uložit do {path}: {error}"
        ),
        "python_default_relaunch": (
            "Používám nejnovější nainstalovaný Python s Tkinterem: {python}."
        ),
        "python_version": "Python: {version}",
        "python_executable": "Použitý Python: {path}",
        "source_dir": "Zdroj editoru: {path}",
        "plugin_dir": "Složka pluginů: {path}",
        "plugin_count": "Počet nalezených pluginů: {count} (Python: {python}, Lua: {lua}).",
        "plugin_none": "Nebyly nalezeny žádné Python ani Lua pluginy.",
        "plugin_names": "Pluginy: {names}",
        "lua_available": "Podpora Lua: dostupná ({runtime})",
        "lua_missing": (
            "Podpora Lua: Lupa není dostupná v Pythonu {python}. "
            "Nainstaluj ji pro tento Python příkazem: {command}"
        ),
        "lua_broken": "Lupa je nalezená, ale nepodařilo se ji načíst: {error}",
        "lua_relaunch": (
            "V tomto Pythonu Lupa není dostupná. NotepadX znovu spustím "
            "pomocí {python}, kde podpora Lua funguje."
        ),
        "tkinter_missing": "Tkinter je povinný, ale v Pythonu {python} není dostupný: {error}",
        "tkinter_alternate_prompt": "Tkinter je dostupný v Pythonu {python}. Použít ho?",
        "tkinter_download_prompt": "Otevřít oficiální stránku Pythonu a stáhnout instalátor Tkinteru?",
        "tkinter_downloaded": "V instalátoru Pythonu zapni podporu Tcl/Tk a pak NotepadX spusť znovu.",
        "tkinter_required": "NotepadX bez Tkinteru nelze spustit.",
        "interpreter_relaunch": "Znovu spouštím NotepadX pomocí Pythonu {python}.",
        "lupa_alternate_prompt": "Lupa je dostupná v Pythonu {python}. Spustit NotepadX s tímto Pythonem?",
        "lupa_alternate_retry_prompt": (
            "Lupu se nepodařilo nainstalovat. Spustit NotepadX pomocí Pythonu "
            "{python}, kde je podpora Lua dostupná?"
        ),
        "lupa_install_prompt": "Zkusit nainstalovat podporu Lua pouze z předpřipraveného balíčku? Kompilace ze zdrojů se nespustí.",
        "lupa_install_start": "Hledám předpřipravený balíček Lupa pro Python {python}...",
        "lupa_install_failed": (
            "Kompatibilní balíček Lupa se nepodařilo nainstalovat (kód {code}); "
            "kompilace ze zdrojů je zakázaná. Python pluginy dál fungují; pro Lua "
            "pluginy použij Python, kde je Lupa dostupná."
        ),
        "lupa_install_ok": "Podpora Lua je připravena.",
        "lupa_continue_without": "Pokračuji bez Lua pluginů.",
        "prompt_enter": "Stiskni Enter pro otevření NotepadX, nebo napiš q pro ukončení.",
        "prompt_exit": "Stiskni Enter pro ukončení.",
        "minimize_terminal_error": "Uložená volba minimalizace terminálu není platná.",
        "taskbar_icon_error": "Nepodařilo se nastavit ikonu NotepadX na hlavním panelu: {error}",
        "console_minimize_error": "Terminál launcheru se nepodařilo minimalizovat: {error}",
        "update_checking": "Kontroluji aktualizace...",
        "update_current": "NotepadX je aktuální ({version}).",
        "update_available": "Je dostupná aktualizace: {latest} (aktuální: {current}) - {url}",
        "update_release": "Poslední vydaná verze: {latest} - {url}",
        "update_unpublished": "Na GitHubu zatím není zveřejněna žádná verze.",
        "update_failed": "Aktualizace se nepodařilo ověřit: {error}",
        "download_failed": "Stránku pro stažení Pythonu se nepodařilo otevřít: {error}",
        "rust_available": "Rust skener: binární soubor nalezen",
        "rust_missing": "Rust skener: není sestaven, použije se Python fallback",
        "starting": "Spouštím okno editoru...",
        "source_missing": "Zdrojový soubor editoru nebyl nalezen: {path}",
        "plugin_error": "Složku pluginů se nepodařilo přečíst: {error}",
    },
}


def _settings_path():
    settings_path = ROOT_DIR / "settings.json"
    if settings_path.is_file():
        return settings_path
    if os.name == "nt":
        config_root = Path(os.environ.get("APPDATA") or Path.home())
    else:
        config_root = Path(
            os.environ.get("XDG_CONFIG_HOME")
            or Path.home() / ".config"
        )
    legacy_path = config_root / "PoznamkovyEditor" / "settings.json"
    return legacy_path if legacy_path.is_file() else settings_path


def _read_language(settings_path):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        return "en", None
    except (OSError, json.JSONDecodeError) as error:
        return "en", str(error)

    if not isinstance(settings, dict):
        return "en", "settings.json must contain a JSON object."
    language = settings.get("language", "en")
    if not isinstance(language, str) or language not in MESSAGES:
        return "en", f"Unsupported interface language: {language!r}."
    return language, None


def _read_python(settings_path):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        return None, None
    except (OSError, json.JSONDecodeError) as error:
        return None, str(error)

    if not isinstance(settings, dict):
        return None, "settings.json must contain a JSON object."
    python_path = settings.get("python")
    if python_path is None:
        return None, None
    if not isinstance(python_path, str):
        return None, "The 'python' setting must be a path string."
    python_path = python_path.strip()
    if not python_path:
        return None, None

    path = Path(python_path).expanduser()
    if not path.is_absolute():
        path = ROOT_DIR / path
    return path, None


def _read_minimize_terminal(settings_path):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        return True, None
    except (OSError, json.JSONDecodeError) as error:
        return True, str(error)

    if not isinstance(settings, dict):
        return True, "settings.json must contain a JSON object."
    minimize = settings.get("minimize_terminal_after_start", True)
    if isinstance(minimize, bool):
        return minimize, None
    return True, "minimize_terminal_after_start must be a boolean."


def _save_python_setting(settings_path, python_path):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        settings = {}
    except (OSError, json.JSONDecodeError) as error:
        return error

    if not isinstance(settings, dict):
        return ValueError("settings.json must contain a JSON object.")

    settings["python"] = str(python_path)
    temporary_path = None
    try:
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=settings_path.parent,
            prefix=f".{settings_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as settings_file:
            temporary_path = Path(settings_file.name)
            json.dump(settings, settings_file, ensure_ascii=False, indent=2)
            settings_file.write("\n")
        os.replace(temporary_path, settings_path)
    except OSError as error:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError as cleanup_error:
                return OSError(
                    f"{error}; temporary settings cleanup failed: {cleanup_error}"
                )
        return error
    return None


def _message(locale, key, **values):
    return MESSAGES[locale][key].format(**values)


def _available_plugins():
    if not PLUGIN_DIR.is_dir():
        return []
    return sorted(
        (
            path
            for path in PLUGIN_DIR.iterdir()
            if path.is_file()
            and path.suffix.casefold() in (".py", ".lua")
            and not path.name.startswith("_")
        ),
        key=lambda path: path.name.casefold(),
    )


def _rust_scanner_path():
    filename = {
        "nt": "paged_scanner.dll",
        "darwin": "libpaged_scanner.dylib",
    }.get(os.name, "libpaged_scanner.so")
    return SOURCE_DIR / "rust" / "target" / "release" / filename


def _python_has_features(python_path, require_lua=False):
    probe = "import tkinter"
    if require_lua:
        probe += "; from lupa import LuaRuntime"
    try:
        result = subprocess.run(
            [
                str(python_path),
                "-c",
                probe,
            ],
            capture_output=True,
            check=False,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def _python_has_lua(python_path):
    return _python_has_features(python_path, require_lua=True)


def _current_python_has_tkinter():
    try:
        import tkinter
    except (ImportError, OSError):
        return False
    return tkinter is not None


def _current_tkinter_error():
    try:
        import tkinter
    except (ImportError, OSError) as error:
        return str(error)
    if tkinter is None:
        return "the tkinter module could not be imported"
    return None


def _current_python_has_lua():
    try:
        from lupa import LuaRuntime
    except (ImportError, OSError):
        return False
    return LuaRuntime is not None


def _installed_python_candidates():
    if os.name != "nt":
        return []
    launcher = shutil.which("py")
    if not launcher:
        return []
    try:
        result = subprocess.run(
            [launcher, "-0p"],
            capture_output=True,
            check=False,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    if result.returncode:
        return []

    candidates = []
    for line in result.stdout.splitlines():
        match = re.match(
            r"^\s*-V:(\d+)\.(\d+)\S*\s+(?:\*\s+)?(.+?)\s*$",
            line,
        )
        if match:
            version = (int(match.group(1)), int(match.group(2)))
            candidate = Path(match.group(3).strip('"'))
            candidates.append((version, candidate))
    candidates.sort(key=lambda item: item[0], reverse=True)
    return [candidate for _, candidate in candidates]


def _find_latest_python_with_tkinter():
    for candidate in _installed_python_candidates():
        if _python_has_features(candidate):
            return candidate
    return None


def _find_python_with_tkinter(require_lua=False):
    current_python = os.path.normcase(os.path.abspath(sys.executable))
    for candidate in _installed_python_candidates():
        if os.path.normcase(os.path.abspath(candidate)) == current_python:
            continue
        if _python_has_features(candidate, require_lua=require_lua):
            return candidate
    return None


def _find_python_with_lua():
    return _find_python_with_tkinter(require_lua=True)


def _ask(language, key, default=False, **values):
    prompt = _message(language, key, **values)
    suffix = " [Y/n]: " if default else " [y/N]: "
    try:
        answer = input(prompt + suffix).strip().casefold()
    except EOFError:
        return default
    if not answer:
        return default
    return answer in ("y", "yes", "j", "ja", "jo", "ano")


def _pause(language, key):
    try:
        answer = input(_message(language, key) + " ")
    except EOFError:
        return True
    return answer.strip().casefold() != "q"


def _set_taskbar_app_id(language):
    if os.name != "nt":
        return
    try:
        set_app_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = [ctypes.c_wchar_p]
        set_app_id.restype = ctypes.c_long
        result = set_app_id(APP_USER_MODEL_ID)
        if result:
            raise OSError(f"HRESULT 0x{result & 0xFFFFFFFF:08X}")
    except (AttributeError, OSError) as error:
        print(
            _message(language, "taskbar_icon_error", error=error),
            file=sys.stderr,
            flush=True,
        )


def _minimize_console(language):
    if os.name != "nt":
        return
    try:
        get_console_window = ctypes.windll.kernel32.GetConsoleWindow
        get_console_window.restype = ctypes.c_void_p
        window = get_console_window()
        if not window:
            return
        show_window = ctypes.windll.user32.ShowWindow
        show_window.argtypes = [ctypes.c_void_p, ctypes.c_int]
        show_window.restype = ctypes.c_bool
        show_window(window, SW_MINIMIZE)
    except (AttributeError, OSError) as error:
        print(
            _message(language, "console_minimize_error", error=error),
            file=sys.stderr,
            flush=True,
        )


def _relaunch_with_python(python_path):
    environment = os.environ.copy()
    environment.pop("NOTEPADX_LUA_RUNTIME_RELAUNCHED", None)
    return subprocess.run(
        [
            str(python_path),
            str(Path(__file__).resolve()),
            *sys.argv[1:],
        ],
        cwd=ROOT_DIR,
        env=environment,
        check=False,
    ).returncode


def _switch_to_python(language, python_path):
    settings_path = _settings_path()
    save_error = _save_python_setting(settings_path, python_path)
    if save_error:
        print(
            _message(
                language,
                "python_setting_save_failed",
                path=settings_path,
                error=save_error,
            ),
            file=sys.stderr,
            flush=True,
        )
        return 1
    print(
        _message(
            language,
            "interpreter_relaunch",
            python=python_path,
        ),
        flush=True,
    )
    try:
        return _relaunch_with_python(python_path)
    except OSError as error:
        print(str(error), file=sys.stderr, flush=True)
        return 1


def _install_lua_support(language):
    requirements = SOURCE_DIR / "requirements.txt"
    print(
        _message(
            language,
            "lupa_install_start",
            python=sys.executable,
        ),
        flush=True,
    )
    try:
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
    except OSError as error:
        print(
            _message(language, "lupa_broken", error=error),
            file=sys.stderr,
            flush=True,
        )
        return False
    if result.returncode:
        print(
            _message(language, "lupa_install_failed", code=result.returncode),
            flush=True,
        )
        return False
    if not _current_python_has_lua():
        print(
            _message(
                language,
                "lupa_broken",
                error="The package installed, but LuaRuntime still cannot be imported.",
            ),
            flush=True,
        )
        return False
    print(_message(language, "lupa_install_ok"), flush=True)
    return True


def _open_tkinter_download(language):
    try:
        opened = webbrowser.open(PYTHON_DOWNLOAD_URL)
    except webbrowser.Error as error:
        opened = False
        print(
            _message(language, "download_failed", error=error),
            file=sys.stderr,
            flush=True,
        )
    if opened:
        print(_message(language, "tkinter_downloaded"), flush=True)
    else:
        print(
            _message(
                language,
                "download_failed",
                error=PYTHON_DOWNLOAD_URL,
            ),
            file=sys.stderr,
            flush=True,
        )


def _parse_version(value):
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", value.strip())
    return tuple(map(int, match.groups())) if match else None


def _check_updates(language):
    print(_message(language, "update_checking"), flush=True)
    request = Request(
        GITHUB_RELEASE_URL,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "NotepadX-launcher",
        },
    )
    try:
        with urlopen(request, timeout=5) as response:
            release = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            print(_message(language, "update_unpublished"), flush=True)
        else:
            print(
                _message(language, "update_failed", error=error),
                flush=True,
            )
        return
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        print(
            _message(language, "update_failed", error=error),
            flush=True,
        )
        return

    if not isinstance(release, dict):
        print(
            _message(
                language,
                "update_failed",
                error="GitHub returned an unexpected response.",
            ),
            flush=True,
        )
        return
    latest = str(release.get("tag_name", "")).strip()
    release_url = str(release.get("html_url", "")).strip()
    latest_version = _parse_version(latest)
    current_version = _parse_version(APP_VERSION)
    if latest_version is None or current_version is None:
        print(
            _message(
                language,
                "update_release",
                latest=latest or "unknown",
                url=release_url or GITHUB_RELEASE_URL,
            ),
            flush=True,
        )
    elif latest_version > current_version:
        print(
            _message(
                language,
                "update_available",
                latest=latest,
                current=APP_VERSION,
                url=release_url or GITHUB_RELEASE_URL,
            ),
            flush=True,
        )
    else:
        print(
            _message(language, "update_current", version=APP_VERSION),
            flush=True,
        )


def _print_startup_info(language, settings_path, settings_error, plugins):
    def message(key, **values):
        print(_message(language, key, **values), flush=True)

    message("launching")
    language_name = "English" if language == "en" else "Čeština"
    message(
        "settings_language",
        language=language_name,
        code=language,
    )
    message("settings_file", path=settings_path)
    message("app_version", version=APP_VERSION)
    if settings_error:
        message("settings_error", error=settings_error)
    message("python_version", version=sys.version.split()[0])
    message("python_executable", path=sys.executable)
    message("source_dir", path=SOURCE_DIR)
    message("plugin_dir", path=PLUGIN_DIR)

    python_count = sum(path.suffix.casefold() == ".py" for path in plugins)
    lua_count = sum(path.suffix.casefold() == ".lua" for path in plugins)
    if plugins:
        message(
            "plugin_count",
            count=len(plugins),
            python=python_count,
            lua=lua_count,
        )
        message("plugin_names", names=", ".join(path.name for path in plugins))
    else:
        message("plugin_none")

    try:
        from lupa import LuaRuntime
    except ImportError:
        requirements = SOURCE_DIR / "requirements.txt"
        command = (
            f'"{sys.executable}" -m pip install --only-binary=:all: '
            f'-r "{requirements}"'
        )
        message(
            "lua_missing",
            python=sys.executable,
            command=command,
        )
    except OSError as error:
        message("lua_broken", error=error)
    else:
        message("lua_available", runtime=LuaRuntime.__module__)
    message(
        "rust_available"
        if _rust_scanner_path().is_file()
        else "rust_missing"
    )
    message("starting")


def main():
    settings_path = _settings_path()
    language, settings_error = _read_language(settings_path)
    minimize_terminal, minimize_error = _read_minimize_terminal(settings_path)
    if minimize_error and not settings_error:
        settings_error = _message(language, "minimize_terminal_error")
    configured_python, python_error = _read_python(settings_path)
    if python_error and not settings_error:
        settings_error = python_error
    if not ENTRY_POINT.is_file():
        print(
            _message(language, "source_missing", path=ENTRY_POINT),
            file=sys.stderr,
            flush=True,
        )
        return 1
    if configured_python:
        if not configured_python.is_file():
            settings_error = settings_error or _message(
                language,
                "python_setting_invalid",
                python=configured_python,
            )
            configured_python = None
        else:
            current_python = os.path.normcase(os.path.abspath(sys.executable))
            selected_python = os.path.normcase(
                os.path.abspath(configured_python)
            )
            if selected_python != current_python:
                if not _python_has_features(configured_python):
                    settings_error = settings_error or _message(
                        language,
                        "python_setting_invalid",
                        python=configured_python,
                    )
                    configured_python = None
                else:
                    print(
                        _message(
                            language,
                            "python_setting_relaunch",
                            python=configured_python,
                        ),
                        flush=True,
                    )
                    try:
                        return _relaunch_with_python(configured_python)
                    except OSError as error:
                        print(str(error), file=sys.stderr, flush=True)
                        return 1
    if not configured_python:
        latest_python = _find_latest_python_with_tkinter()
        if latest_python:
            current_python = os.path.normcase(os.path.abspath(sys.executable))
            selected_python = os.path.normcase(os.path.abspath(latest_python))
            if selected_python != current_python:
                print(
                    _message(
                        language,
                        "python_default_relaunch",
                        python=latest_python,
                    ),
                    flush=True,
                )
                try:
                    return _relaunch_with_python(latest_python)
                except OSError as error:
                    print(str(error), file=sys.stderr, flush=True)
                    return 1
    try:
        plugins = _available_plugins()
    except OSError as error:
        print(
            _message(language, "plugin_error", error=error),
            file=sys.stderr,
            flush=True,
        )
        return 1

    tkinter_error = _current_tkinter_error()
    if tkinter_error:
        print(
            _message(
                language,
                "tkinter_missing",
                python=sys.executable,
                error=tkinter_error,
            ),
            flush=True,
        )
        alternate_python = _find_python_with_tkinter()
        if alternate_python and _ask(
            language,
            "tkinter_alternate_prompt",
            default=True,
            python=alternate_python,
        ):
            return _switch_to_python(language, alternate_python)
        if _ask(language, "tkinter_download_prompt"):
            _open_tkinter_download(language)
        print(_message(language, "tkinter_required"), flush=True)
        _pause(language, "prompt_exit")
        return 1

    if not _current_python_has_lua():
        alternate_python = _find_python_with_lua()
        if alternate_python and _ask(
            language,
            "lupa_alternate_prompt",
            default=True,
            python=alternate_python,
        ):
            return _switch_to_python(language, alternate_python)
        if _ask(language, "lupa_install_prompt"):
            lua_installed = _install_lua_support(language)
            if not lua_installed:
                if alternate_python and _ask(
                    language,
                    "lupa_alternate_retry_prompt",
                    python=alternate_python,
                ):
                    return _switch_to_python(language, alternate_python)
                print(_message(language, "lupa_continue_without"), flush=True)
        else:
            print(_message(language, "lupa_continue_without"), flush=True)

    _print_startup_info(language, settings_path, settings_error, plugins)
    _check_updates(language)
    if not _pause(language, "prompt_enter"):
        return 0
    _set_taskbar_app_id(language)
    if minimize_terminal:
        _minimize_console(language)
    sys.path.insert(0, str(SOURCE_DIR))
    runpy.run_path(str(ENTRY_POINT), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())