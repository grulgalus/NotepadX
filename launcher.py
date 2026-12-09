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
SW_RESTORE = 9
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
        "prompt_enter": "Press Enter to open NotepadX, type s for launcher settings, or q to quit.",
        "launcher_settings_title": "NotepadX Launcher settings",
        "launcher_settings_subtitle": "Choose how NotepadX starts on this computer.",
        "launcher_gui_enabled": "Open the full launcher window at startup",
        "launcher_gui_hint": "This changes the next startup. Press S in console mode to change it back.",
        "launcher_settings_language": "Launcher language",
        "launcher_settings_python": "Python interpreter (blank = automatic)",
        "launcher_settings_python_hint": "Leave empty to use the newest installed Python with Tkinter.",
        "launcher_settings_browse": "Browse…",
        "launcher_settings_minimize": "Minimize terminal when launcher GUI opens",
        "launcher_home_title": "NotepadX Launcher",
        "launcher_home_subtitle": "Your workspace is ready.",
        "launcher_home_python": "Python: {python}",
        "launcher_home_version": "Version {version}",
        "launcher_home_launch": "Launch NotepadX",
        "launcher_home_settings": "Settings",
        "launcher_home_exit": "Exit",
        "launcher_settings_save": "Save",
        "launcher_settings_cancel": "Cancel",
        "launcher_settings_python_invalid": "Select an existing Python executable with Tkinter.",
        "launcher_settings_save_error": "Could not save launcher settings: {error}",
        "launcher_settings_saved": "Launcher settings saved.",
        "launcher_settings_restart": "Restarting NotepadX with the selected Python: {python}",
        "launcher_settings_restart_auto": "Restarting NotepadX to apply automatic Python selection.",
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
        "prompt_enter": "Stiskni Enter pro otevření NotepadX, s pro nastavení launcheru, nebo q pro ukončení.",
        "launcher_settings_title": "Nastavení launcheru NotepadX",
        "launcher_settings_subtitle": "Vyber, jak se má NotepadX spouštět na tomto počítači.",
        "launcher_gui_enabled": "Při spuštění otevřít celé okno launcheru",
        "launcher_gui_hint": "Změna se projeví při příštím spuštění. V konzolovém režimu ji změň stiskem S.",
        "launcher_settings_language": "Jazyk launcheru",
        "launcher_settings_python": "Python interpreter (prázdné = automaticky)",
        "launcher_settings_python_hint": "Ponech prázdné pro nejnovější nainstalovaný Python s Tkinterem.",
        "launcher_settings_browse": "Procházet…",
        "launcher_settings_minimize": "Při otevření GUI minimalizovat terminál",
        "launcher_home_title": "Launcher NotepadX",
        "launcher_home_subtitle": "Všechno je připravené.",
        "launcher_home_python": "Python: {python}",
        "launcher_home_version": "Verze {version}",
        "launcher_home_launch": "Spustit NotepadX",
        "launcher_home_settings": "Nastavení",
        "launcher_home_exit": "Ukončit",
        "launcher_settings_save": "Uložit",
        "launcher_settings_cancel": "Zrušit",
        "launcher_settings_python_invalid": "Vyber existující Python s podporou Tkinteru.",
        "launcher_settings_save_error": "Nastavení launcheru se nepodařilo uložit: {error}",
        "launcher_settings_saved": "Nastavení launcheru uloženo.",
        "launcher_settings_restart": "Znovu spouštím NotepadX s vybraným Pythonem: {python}",
        "launcher_settings_restart_auto": "Znovu spouštím NotepadX pro použití automatického výběru Pythonu.",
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
    return ROOT_DIR / "launcher-settings.json"


def _legacy_settings_path(settings_path):
    if os.path.normcase(os.path.abspath(settings_path)) != os.path.normcase(
        os.path.abspath(_settings_path())
    ):
        return None

    root_settings = ROOT_DIR / "settings.json"
    if root_settings.is_file():
        return root_settings
    if os.name == "nt":
        config_root = Path(os.environ.get("APPDATA") or Path.home())
    else:
        config_root = Path(
            os.environ.get("XDG_CONFIG_HOME")
            or Path.home() / ".config"
        )
    legacy_path = config_root / "PoznamkovyEditor" / "settings.json"
    return legacy_path if legacy_path.is_file() else root_settings


def _read_settings_object(settings_path):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        legacy_path = _legacy_settings_path(settings_path)
        if legacy_path is None or legacy_path == settings_path:
            return {}, None
        try:
            with legacy_path.open("r", encoding="utf-8") as settings_file:
                settings = json.load(settings_file)
        except FileNotFoundError:
            return {}, None
        except (OSError, json.JSONDecodeError) as error:
            return {}, str(error)
    except (OSError, json.JSONDecodeError) as error:
        return {}, str(error)

    if not isinstance(settings, dict):
        return {}, "settings file must contain a JSON object."
    return settings, None


def _read_language(settings_path):
    settings, error = _read_settings_object(settings_path)
    if error:
        return "en", error
    language = settings.get("language", "en")
    if not isinstance(language, str) or language not in MESSAGES:
        return "en", f"Unsupported interface language: {language!r}."
    return language, None


def _read_python(settings_path):
    settings, error = _read_settings_object(settings_path)
    if error:
        return None, error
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
    settings, error = _read_settings_object(settings_path)
    if error:
        return True, error
    minimize = settings.get("minimize_terminal_after_start", True)
    if isinstance(minimize, bool):
        return minimize, None
    return True, "minimize_terminal_after_start must be a boolean."


def _read_launcher_gui_enabled(settings_path):
    settings, error = _read_settings_object(settings_path)
    if error:
        return False, error
    enabled = settings.get("launcher_gui_enabled", False)
    if isinstance(enabled, bool):
        return enabled, None
    return False, "launcher_gui_enabled must be a boolean."


def _read_legacy_launcher_settings(settings_path):
    legacy_path = _legacy_settings_path(settings_path)
    if legacy_path is None or legacy_path == settings_path:
        return {}, None
    try:
        with legacy_path.open("r", encoding="utf-8") as settings_file:
            legacy_settings = json.load(settings_file)
    except FileNotFoundError:
        return {}, None
    except (OSError, json.JSONDecodeError) as error:
        return {}, error

    if not isinstance(legacy_settings, dict):
        return {}, ValueError("The legacy settings file must contain a JSON object.")
    return {
        key: legacy_settings[key]
        for key in (
            "language",
            "python",
            "minimize_terminal_after_start",
            "launcher_gui_enabled",
        )
        if key in legacy_settings
    }, None


def _save_python_setting(settings_path, python_path):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        settings, error = _read_legacy_launcher_settings(settings_path)
        if error:
            return error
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


def _save_launcher_settings(
    settings_path,
    language,
    python_path,
    minimize_terminal,
    gui_enabled,
):
    try:
        with settings_path.open("r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        settings, error = _read_legacy_launcher_settings(settings_path)
        if error:
            return error
    except (OSError, json.JSONDecodeError) as error:
        return error

    if not isinstance(settings, dict):
        return ValueError("settings.json must contain a JSON object.")

    settings["language"] = language
    settings["python"] = str(python_path)
    settings["minimize_terminal_after_start"] = minimize_terminal
    settings["launcher_gui_enabled"] = gui_enabled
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


def _show_launcher_settings(settings_path, parent=None):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    _set_process_dpi_awareness()
    language, language_error = _read_language(settings_path)
    _set_taskbar_app_id(language)
    python_path, python_error = _read_python(settings_path)
    minimize_terminal, minimize_error = _read_minimize_terminal(settings_path)
    gui_enabled, gui_error = _read_launcher_gui_enabled(settings_path)
    settings_errors = [
        error
        for error in (language_error, python_error, minimize_error, gui_error)
        if error
    ]

    dialog = tk.Toplevel(parent) if parent else tk.Tk()
    if parent:
        dialog.transient(parent)
        dialog.grab_set()
    dialog.title(_message(language, "launcher_settings_title"))
    dialog.resizable(True, True)
    dialog.configure(bg="#10131a")
    if os.name == "nt":
        icon_path = str(SOURCE_DIR / "text_editor.ico")
        dialog.iconbitmap(default=icon_path)
        dialog.iconbitmap(icon_path)

    style = ttk.Style(dialog)
    style.configure(
        "Launcher.TEntry",
        padding=(10, 8),
        font=("Segoe UI", 11),
    )
    style.configure(
        "Launcher.TCombobox",
        padding=(10, 8),
        font=("Segoe UI", 11),
    )
    style.configure(
        "Launcher.TButton",
        padding=(12, 8),
        font=("Segoe UI", 10),
    )
    content = tk.Frame(dialog, bg="#10131a", padx=32, pady=28)
    content.pack(fill="both", expand=True)
    tk.Label(
        content,
        text=_message(language, "launcher_settings_title"),
        bg="#10131a",
        fg="#edf1f8",
        font=("Segoe UI", 20, "bold"),
    ).pack(anchor="w")
    tk.Label(
        content,
        text=_message(language, "launcher_settings_subtitle"),
        bg="#10131a",
        fg="#98a3b5",
        font=("Segoe UI", 10),
    ).pack(anchor="w", pady=(5, 20))

    card = tk.Frame(
        content,
        bg="#181d27",
        padx=20,
        pady=20,
        highlightbackground="#2b3445",
        highlightthickness=1,
    )
    card.pack(fill="x")
    card.columnconfigure(1, weight=1)

    tk.Label(
        card,
        text=_message(language, "launcher_settings_language"),
        bg="#181d27",
        fg="#edf1f8",
        font=("Segoe UI", 11),
    ).grid(row=0, column=0, sticky="w", padx=(0, 20), pady=(0, 18))
    language_names = {"English": "en", "Čeština": "cs"}
    language_label = tk.StringVar(
        value=next(
            label for label, code in language_names.items() if code == language
        )
    )
    language_box = ttk.Combobox(
        card,
        textvariable=language_label,
        values=tuple(language_names),
        state="readonly",
        width=30,
        style="Launcher.TCombobox",
    )
    language_box.grid(row=0, column=1, columnspan=2, sticky="ew", pady=(0, 18))

    tk.Label(
        card,
        text=_message(language, "launcher_settings_python"),
        bg="#181d27",
        fg="#edf1f8",
        font=("Segoe UI", 11),
    ).grid(row=1, column=0, sticky="w", padx=(0, 20))
    python_value = tk.StringVar(value=str(python_path) if python_path else "")
    python_entry = ttk.Entry(
        card,
        textvariable=python_value,
        width=44,
        style="Launcher.TEntry",
    )
    python_entry.grid(row=1, column=1, sticky="ew", padx=(0, 10))

    def browse_python():
        selected = filedialog.askopenfilename(
            parent=dialog,
            title=_message(language, "launcher_settings_python"),
            filetypes=[
                ("Python", "python.exe" if os.name == "nt" else "python*"),
                ("All files", "*.*"),
            ],
        )
        if selected:
            python_value.set(selected)

    ttk.Button(
        card,
        text=_message(language, "launcher_settings_browse"),
        command=browse_python,
        style="Launcher.TButton",
    ).grid(row=1, column=2, sticky="ew")
    tk.Label(
        card,
        text=_message(language, "launcher_settings_python_hint"),
        bg="#181d27",
        fg="#98a3b5",
        font=("Segoe UI", 9),
    ).grid(row=2, column=1, columnspan=2, sticky="w", pady=(7, 18))

    minimize_value = tk.BooleanVar(value=minimize_terminal)
    tk.Checkbutton(
        card,
        text=_message(language, "launcher_settings_minimize"),
        variable=minimize_value,
        bg="#181d27",
        fg="#edf1f8",
        activebackground="#181d27",
        activeforeground="#edf1f8",
        selectcolor="#202735",
        font=("Segoe UI", 11),
        bd=0,
        highlightthickness=0,
    ).grid(row=3, column=0, columnspan=3, sticky="w")
    gui_enabled_value = tk.BooleanVar(value=gui_enabled)
    tk.Checkbutton(
        card,
        text=_message(language, "launcher_gui_enabled"),
        variable=gui_enabled_value,
        bg="#181d27",
        fg="#edf1f8",
        activebackground="#181d27",
        activeforeground="#edf1f8",
        selectcolor="#202735",
        font=("Segoe UI", 11),
        bd=0,
        highlightthickness=0,
    ).grid(row=4, column=0, columnspan=3, sticky="w", pady=(14, 0))
    tk.Label(
        card,
        text=_message(language, "launcher_gui_hint"),
        bg="#181d27",
        fg="#98a3b5",
        font=("Segoe UI", 9),
    ).grid(row=5, column=0, columnspan=3, sticky="w", pady=(5, 0))

    result = {"settings": None}

    def save():
        selected_python = python_value.get().strip()
        if selected_python:
            candidate = Path(selected_python).expanduser()
            if not candidate.is_absolute():
                candidate = ROOT_DIR / candidate
            if not candidate.is_file() or not _python_has_features(candidate):
                messagebox.showerror(
                    _message(language, "launcher_settings_title"),
                    _message(language, "launcher_settings_python_invalid"),
                    parent=dialog,
                )
                return
            selected_python = str(candidate.resolve())

        selected_language = language_names[language_label.get()]
        error = _save_launcher_settings(
            settings_path,
            selected_language,
            selected_python,
            minimize_value.get(),
            gui_enabled_value.get(),
        )
        if error:
            messagebox.showerror(
                _message(language, "launcher_settings_title"),
                _message(language, "launcher_settings_save_error", error=error),
                parent=dialog,
            )
            return
        result["settings"] = {
            "language": selected_language,
            "python": selected_python,
            "gui_enabled": gui_enabled_value.get(),
            "minimize_terminal": minimize_value.get(),
        }
        dialog.destroy()

    if settings_errors:
        tk.Label(
            content,
            text="\n".join(settings_errors),
            bg="#10131a",
            fg="#ffb4ab",
            justify="left",
            wraplength=680,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(12, 0))

    buttons = tk.Frame(content, bg="#10131a")
    buttons.pack(fill="x", pady=(24, 0))
    ttk.Button(
        buttons,
        text=_message(language, "launcher_settings_cancel"),
        command=dialog.destroy,
        style="Launcher.TButton",
    ).pack(side="right", padx=(8, 0))
    tk.Button(
        buttons,
        text=_message(language, "launcher_settings_save"),
        command=save,
        bg="#4f6df5",
        fg="#ffffff",
        activebackground="#7187ff",
        activeforeground="#ffffff",
        relief="flat",
        bd=0,
        padx=18,
        pady=9,
        font=("Segoe UI", 10, "bold"),
        cursor="hand2",
        takefocus=True,
    ).pack(side="right")

    dialog.bind("<Escape>", lambda _event: dialog.destroy())
    dialog.bind("<Return>", lambda _event: save())
    dialog.update_idletasks()
    width = min(860, max(720, dialog.winfo_screenwidth() - 60))
    height = min(590, max(500, dialog.winfo_screenheight() - 80))
    dialog.minsize(680, 470)
    dialog.geometry(
        f"{width}x{height}"
        f"+{(dialog.winfo_screenwidth() - width) // 2}"
        f"+{(dialog.winfo_screenheight() - height) // 2}"
    )
    python_entry.focus_set()
    if parent:
        parent.wait_window(dialog)
    else:
        dialog.mainloop()
    return result["settings"]


def _message(locale, key, **values):
    return MESSAGES[locale][key].format(**values)


def _set_process_dpi_awareness():
    if os.name != "nt":
        return
    try:
        set_context = ctypes.windll.user32.SetProcessDpiAwarenessContext
        set_context.argtypes = [ctypes.c_void_p]
        set_context.restype = ctypes.c_bool
        if set_context(ctypes.c_void_p(-4)):
            return
    except (AttributeError, OSError):
        pass

    try:
        set_awareness = ctypes.windll.shcore.SetProcessDpiAwareness
        set_awareness.argtypes = [ctypes.c_int]
        set_awareness.restype = ctypes.c_long
        if set_awareness(2) == 0:
            return
    except (AttributeError, OSError):
        pass

    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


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


def _restore_console(language):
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
        show_window(window, SW_RESTORE)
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


def _settings_restart_target(settings):
    selected_python = settings["python"]
    target_python = (
        Path(selected_python)
        if selected_python
        else _find_latest_python_with_tkinter()
    )
    if not target_python:
        return None
    current_python = os.path.normcase(os.path.abspath(sys.executable))
    selected_python = os.path.normcase(os.path.abspath(target_python))
    return target_python if selected_python != current_python else None


def _show_launcher_home(settings_path, minimize_terminal):
    import tkinter as tk
    from tkinter import ttk

    _set_process_dpi_awareness()
    language, _language_error = _read_language(settings_path)
    _set_taskbar_app_id(language)

    dialog = tk.Tk()
    dialog.title(_message(language, "launcher_home_title"))
    dialog.configure(bg="#10131a")
    dialog.resizable(True, True)
    if os.name == "nt":
        icon_path = str(SOURCE_DIR / "text_editor.ico")
        dialog.iconbitmap(default=icon_path)
        dialog.iconbitmap(icon_path)

    style = ttk.Style(dialog)
    style.configure(
        "LauncherHome.TButton",
        padding=(14, 9),
        font=("Segoe UI", 10),
    )

    content = tk.Frame(dialog, bg="#10131a", padx=32, pady=28)
    content.pack(fill="both", expand=True)
    tk.Label(
        content,
        text="NotepadX",
        bg="#10131a",
        fg="#edf1f8",
        font=("Segoe UI", 24, "bold"),
    ).pack(anchor="w")
    subtitle = tk.Label(
        content,
        text=_message(language, "launcher_home_subtitle"),
        bg="#10131a",
        fg="#98a3b5",
        font=("Segoe UI", 11),
    )
    subtitle.pack(anchor="w", pady=(5, 22))

    card = tk.Frame(
        content,
        bg="#181d27",
        padx=20,
        pady=18,
        highlightbackground="#2b3445",
        highlightthickness=1,
    )
    card.pack(fill="x")
    version_label = tk.Label(
        card,
        text=_message(language, "launcher_home_version", version=APP_VERSION),
        bg="#181d27",
        fg="#edf1f8",
        font=("Segoe UI", 12, "bold"),
    )
    version_label.pack(anchor="w")
    python_label = tk.Label(
        card,
        text=_message(language, "launcher_home_python", python=sys.executable),
        bg="#181d27",
        fg="#98a3b5",
        font=("Segoe UI", 9),
        wraplength=680,
        justify="left",
    )
    python_label.pack(anchor="w", pady=(8, 0))

    result = {"action": "exit", "python": None}
    minimize_state = {"enabled": minimize_terminal}

    def launch():
        result["action"] = "launch"
        dialog.destroy()

    def open_settings():
        nonlocal language
        settings = _show_launcher_settings(settings_path, parent=dialog)
        if settings is None:
            return

        language = settings["language"]
        dialog.title(_message(language, "launcher_home_title"))
        subtitle.configure(text=_message(language, "launcher_home_subtitle"))
        version_label.configure(
            text=_message(language, "launcher_home_version", version=APP_VERSION)
        )
        python_label.configure(
            text=_message(
                language,
                "launcher_home_python",
                python=sys.executable,
            )
        )
        settings_button.configure(
            text=_message(language, "launcher_home_settings")
        )
        launch_button.configure(text=_message(language, "launcher_home_launch"))
        exit_button.configure(text=_message(language, "launcher_home_exit"))

        target_python = _settings_restart_target(settings)
        if target_python:
            result["action"] = "restart"
            result["python"] = target_python
            dialog.destroy()
            return

        minimize_now = settings["minimize_terminal"]
        if minimize_now and not minimize_state["enabled"]:
            dialog.after(150, lambda: _minimize_console(language))
        elif not minimize_now and minimize_state["enabled"]:
            _restore_console(language)
        minimize_state["enabled"] = minimize_now

    footer = tk.Frame(content, bg="#10131a")
    footer.pack(fill="x", side="bottom", pady=(24, 0))
    exit_button = ttk.Button(
        footer,
        text=_message(language, "launcher_home_exit"),
        command=dialog.destroy,
        style="LauncherHome.TButton",
    )
    exit_button.pack(side="right", padx=(8, 0))
    settings_button = ttk.Button(
        footer,
        text=_message(language, "launcher_home_settings"),
        command=open_settings,
        style="LauncherHome.TButton",
    )
    settings_button.pack(side="right")
    launch_button = tk.Button(
        footer,
        text=_message(language, "launcher_home_launch"),
        command=launch,
        bg="#4f6df5",
        fg="#ffffff",
        activebackground="#7187ff",
        activeforeground="#ffffff",
        relief="flat",
        bd=0,
        padx=18,
        pady=10,
        font=("Segoe UI", 10, "bold"),
        cursor="hand2",
    )
    launch_button.pack(side="left")

    dialog.bind("<Return>", lambda _event: launch())
    dialog.bind("<Escape>", lambda _event: dialog.destroy())
    dialog.update_idletasks()
    width = min(820, max(680, dialog.winfo_screenwidth() - 60))
    height = min(480, max(400, dialog.winfo_screenheight() - 80))
    dialog.minsize(640, 360)
    dialog.geometry(
        f"{width}x{height}"
        f"+{(dialog.winfo_screenwidth() - width) // 2}"
        f"+{(dialog.winfo_screenheight() - height) // 2}"
    )
    if minimize_terminal:
        dialog.after(150, lambda: _minimize_console(language))
    dialog.mainloop()
    return result


def _launch_prompt(language, settings_path):
    prompt = _message(language, "prompt_enter")
    while True:
        try:
            answer = input(prompt + " ").strip().casefold()
        except EOFError:
            return "launch", None

        if answer == "q":
            return "quit", None
        if answer not in ("s", "settings"):
            return "launch", None

        settings = _show_launcher_settings(settings_path)
        if settings is None:
            continue
        language = settings["language"]
        target_python = _settings_restart_target(settings)
        if target_python:
            print(
                _message(
                    language,
                    "launcher_settings_restart"
                    if settings["python"]
                    else "launcher_settings_restart_auto",
                    **(
                        {"python": target_python}
                        if settings["python"]
                        else {}
                    ),
                ),
                flush=True,
            )
            return "restart", target_python
        print(_message(language, "launcher_settings_saved"), flush=True)
        prompt = _message(language, "prompt_enter")


def main():
    settings_path = _settings_path()
    language, settings_error = _read_language(settings_path)
    minimize_terminal, minimize_error = _read_minimize_terminal(settings_path)
    launcher_gui, gui_error = _read_launcher_gui_enabled(settings_path)
    if minimize_error and not settings_error:
        settings_error = _message(language, "minimize_terminal_error")
    if gui_error and not settings_error:
        settings_error = gui_error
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
    if launcher_gui:
        home_result = _show_launcher_home(settings_path, minimize_terminal)
        if home_result["action"] == "exit":
            return 0
        if home_result["action"] == "restart":
            try:
                return _relaunch_with_python(home_result["python"])
            except OSError as error:
                print(str(error), file=sys.stderr, flush=True)
                return 1
    else:
        decision, target_python = _launch_prompt(language, settings_path)
        if decision == "quit":
            return 0
        if decision == "restart":
            try:
                return _relaunch_with_python(target_python)
            except OSError as error:
                print(str(error), file=sys.stderr, flush=True)
                return 1

    language, _language_error = _read_language(settings_path)
    minimize_terminal, minimize_error = _read_minimize_terminal(settings_path)
    if minimize_error:
        print(
            _message(language, "settings_error", error=minimize_error),
            file=sys.stderr,
            flush=True,
        )
    _set_taskbar_app_id(language)
    if minimize_terminal and not launcher_gui:
        _minimize_console(language)
    os.environ["NOTEPADX_LAUNCHER_SETTINGS"] = str(settings_path)
    sys.path.insert(0, str(SOURCE_DIR))
    runpy.run_path(str(ENTRY_POINT), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())