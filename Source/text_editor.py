import hashlib
import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter import font as tkfont

from markdown_preview import render_markdown
from paged_file import measure_text_stats, scan_file
from plugin_manager import PluginManager, PluginPanelAPI


TRANSLATIONS = {
    "en": {
        "window_title": "NotepadX",
        "tagline": "SIMPLE. CLEAR. YOUR WAY.",
        "file_menu": "File",
        "edit_menu": "Edit",
        "settings_menu": "Settings",
        "view_menu": "View",
        "editor_settings": "Editor settings",
        "zoom_in": "Zoom in",
        "zoom_out": "Zoom out",
        "zoom_reset": "Reset zoom",
        "zoom_status": "Font size: {size} pt",
        "toggle_line_numbers": "Toggle line numbers",
        "toggle_word_wrap": "Toggle word wrap",
        "toggle_project_explorer": "Toggle project explorer",
        "markdown_preview": "Markdown preview",
        "markdown_preview_title": "MARKDOWN PREVIEW",
        "new_file": "New file",
        "open_file": "Open file…",
        "open_folder": "Open folder…",
        "open_recent": "Open recent",
        "no_recent_files": "No recent files",
        "missing_recent_file": " (missing)",
        "save": "Save",
        "save_as": "Save as…",
        "close_tab": "Close tab",
        "exit": "Exit",
        "new_button": "＋  New",
        "open_button": "Open",
        "project_title": "PROJECT",
        "refresh_project": "Refresh",
        "project_folder_error": "Could not read folder: {path}",
        "project_folder_status": "Project folder: {path}",
        "project_folder_setting_error": "The saved project folder is invalid.",
        "recent_files_error": "The saved recent-file list is invalid.",
        "find": "Find…",
        "find_replace": "Find and replace…",
        "find_label": "Find",
        "replace_label": "Replace",
        "previous_match": "Previous",
        "next_match": "Next",
        "replace_one": "Replace",
        "replace_all": "Replace all",
        "match_case": "Match case",
        "search_none": "No matches",
        "search_matches": "{count} matches",
        "search_count": "{current} of {total}",
        "search_replaced": "Replaced {count} occurrence(s)",
        "search_scope_block": "Search is limited to the current block in a large file.",
        "lines": "LINES",
        "columns": "COLUMNS",
        "position": "POSITION",
        "lines_short": "LN",
        "columns_short": "COL.",
        "position_short": "POS.",
        "ready": "Ready",
        "settings_title": "Editor settings",
        "settings_header": "Settings",
        "settings_subtitle": "Make the editor work your way.",
        "font_size": "Font size",
        "font_family": "Font family",
        "theme": "Theme",
        "language": "Interface language",
        "tab_width": "Tab width",
        "encoding": "Default encoding",
        "word_wrap": "Wrap long lines",
        "auto_hide_scrollbars": "Hide scrollbars when not needed",
        "line_numbers": "Show line numbers",
        "autosave": "Auto-save every minute",
        "autosave_note": "Auto-save works for files that already have a name.",
        "short_labels": "Use short status labels (LN, COL., POS.)",
        "minimize_terminal_after_start": "Minimize the launcher terminal after startup",
        "restore_open_files": "Restore open files on startup",
        "cancel": "Cancel",
        "apply": "Apply",
        "invalid_font_title": "Invalid font size",
        "invalid_font_message": "Enter a font size from 9 to 28.",
        "invalid_tab_title": "Invalid tab width",
        "invalid_tab_message": "Enter a tab width from 1 to 16.",
        "settings_applied": "Settings applied",
        "settings_load_error": "Could not load settings: {error}",
        "settings_migration_error": "Could not move settings into Documents: {error}",
        "settings_format_error": "The settings file has an invalid format.",
        "theme_error": "The saved theme is not supported.",
        "font_size_error": "The saved font size is invalid.",
        "word_wrap_error": "The saved line-wrap setting is invalid.",
        "auto_hide_scrollbars_error": "The saved scrollbar setting is invalid.",
        "language_error": "The saved interface language is not supported.",
        "font_family_error": "The saved font family is not supported.",
        "tab_width_error": "The saved tab width is invalid.",
        "line_numbers_error": "The saved line-number setting is invalid.",
        "autosave_error": "The saved auto-save setting is invalid.",
        "encoding_error": "The saved encoding is not supported.",
        "short_labels_error": "The saved short-label setting is invalid.",
        "minimize_terminal_error": "The saved terminal-minimize setting is invalid.",
        "restore_open_files_error": "The saved open-file restore setting is invalid.",
        "open_files_error": "The saved open-file list is invalid.",
        "trusted_plugins_error": "The saved plugin trust list is invalid.",
        "settings_save_error": "Could not save settings",
        "python_path_error": "The saved Python executable path is invalid.",
        "plugins_menu": "Plugins",
        "plugin_manager_window": "Plugin manager",
        "plugin_manager_header": "Plugin manager",
        "plugin_manager_subtitle": "Manage trusted Python and Lua plugins.",
        "plugin_name": "Plugin",
        "plugin_language": "Type",
        "plugin_approval": "Approval",
        "plugin_approved": "Approved",
        "plugin_needs_approval": "Needs approval",
        "plugin_refresh": "Refresh",
        "plugin_load_button": "Load",
        "plugin_float": "Float",
        "plugin_dock": "Dock",
        "plugin_manager_close": "Close",
        "plugin_manager_empty": "No Python or Lua plugin files in this folder.",
        "load_plugins": "Load / reload plugins",
        "open_plugins_folder": "Open plugins folder",
        "plugin_trust_title": "Run local plugins?",
        "plugin_trust_message": (
            "Plugins run code with your account's permissions. Only run plugins "
            "you trust. Approve {count} new or changed plugin(s):\n{names}"
        ),
        "plugin_no_files": "No Python or Lua plugins found in:\n{path}",
        "plugin_load_summary": "Loaded {count} plugin(s).",
        "plugin_load_error_title": "Plugin load errors",
        "plugin_load_error_item": "{name}: {error}",
        "plugin_error_title": "Plugin error",
        "plugin_error_message": "Plugin {plugin} failed:\n{error}",
        "lua_runtime_missing": (
            "Lua plugins need Lupa. Restart NotepadX and choose a Python "
            "where Lupa is available, or install a compatible prebuilt wheel "
            "with `python -m pip install --only-binary=:all: "
            "-r Source/requirements.txt`. Source compilation is disabled. "
            "Download: https://pypi.org/project/lupa/"
        ),
        "light_theme": "Flashbang (light)",
        "dark_theme": "Dark",
        "block_count": "Block {current} / {total}",
        "paged_marker": "[blocks]",
        "english": "English",
        "czech": "Czech",
        "utf8": "UTF-8",
        "utf8_bom": "UTF-8 with BOM",
        "open_dialog_title": "Open file",
        "text_files": "Text and source files",
        "all_files": "All files",
        "open_status": "Opened: {path}",
        "open_paged_status": "Opened in blocks: {path}",
        "new_status": "New file",
        "block_status": "Block {current} / {total} · {path}",
        "loading_open_title": "Opening file",
        "loading_open": "Reading and indexing {name}…",
        "loading_block_title": "Loading block",
        "loading_block": "Loading block {index}…",
        "loading_save_title": "Saving file",
        "loading_save": "Saving {name}…",
        "operation_error": "The operation failed",
        "page_store_error": "Could not save the current block",
        "save_error": "Could not save the file",
        "save_dialog_title": "Save file as",
        "text_file": "Text file",
        "saved_status": "Saved: {path}",
        "unsaved_title": "Unsaved changes",
        "confirm_close": "Save changes to “{name}” before closing?",
        "confirm_exit": "Save changes to “{name}” before exiting?",
        "line_position": "Line {line} · Column {column}",
        "line_position_short": "{line}:{column}",
        "settings_warning_title": "Editor settings",
    },
    "cs": {
        "window_title": "NotepadX",
        "tagline": "JEDNODUŠE. PŘEHLEDNĚ. PO SVÉM.",
        "file_menu": "Soubor",
        "edit_menu": "Úpravy",
        "settings_menu": "Nastavení",
        "view_menu": "Zobrazit",
        "editor_settings": "Nastavení editoru",
        "zoom_in": "Přiblížit",
        "zoom_out": "Oddálit",
        "zoom_reset": "Obnovit přiblížení",
        "zoom_status": "Velikost písma: {size} bodů",
        "toggle_line_numbers": "Přepnout čísla řádků",
        "toggle_word_wrap": "Přepnout zalamování",
        "toggle_project_explorer": "Přepnout průzkumník projektu",
        "markdown_preview": "Náhled Markdownu",
        "markdown_preview_title": "NÁHLED MARKDOWNU",
        "new_file": "Nový soubor",
        "open_file": "Otevřít soubor…",
        "open_folder": "Otevřít složku…",
        "open_recent": "Nedávné soubory",
        "no_recent_files": "Žádné nedávné soubory",
        "missing_recent_file": " (chybí)",
        "save": "Uložit",
        "save_as": "Uložit jako…",
        "close_tab": "Zavřít kartu",
        "exit": "Ukončit",
        "new_button": "＋  Nový",
        "open_button": "Otevřít",
        "project_title": "PROJEKT",
        "refresh_project": "Obnovit",
        "project_folder_error": "Složku se nepodařilo načíst: {path}",
        "project_folder_status": "Složka projektu: {path}",
        "project_folder_setting_error": "Uložená složka projektu není platná.",
        "recent_files_error": "Uložený seznam nedávných souborů není platný.",
        "find": "Najít…",
        "find_replace": "Najít a nahradit…",
        "find_label": "Najít",
        "replace_label": "Nahradit",
        "previous_match": "Předchozí",
        "next_match": "Další",
        "replace_one": "Nahradit",
        "replace_all": "Nahradit vše",
        "match_case": "Rozlišovat velikost písmen",
        "search_none": "Nic nenalezeno",
        "search_matches": "Počet shod: {count}",
        "search_count": "{current} z {total}",
        "search_replaced": "Nahrazeno výskytů: {count}",
        "search_scope_block": "Ve velkém souboru se hledá jen v právě otevřeném bloku.",
        "lines": "ŘÁDKŮ",
        "columns": "SLOUPCŮ",
        "position": "POZICE",
        "lines_short": "Ř.",
        "columns_short": "SL.",
        "position_short": "POZ.",
        "ready": "Připraveno",
        "settings_title": "Nastavení editoru",
        "settings_header": "Nastavení",
        "settings_subtitle": "Přizpůsob si editor podle sebe.",
        "font_size": "Velikost písma",
        "font_family": "Typ písma",
        "theme": "Barevný motiv",
        "language": "Jazyk rozhraní",
        "tab_width": "Šířka tabulátoru",
        "encoding": "Výchozí kódování",
        "word_wrap": "Zalamovat dlouhé řádky",
        "auto_hide_scrollbars": "Skrývat nepotřebné posuvníky",
        "line_numbers": "Zobrazovat čísla řádků",
        "autosave": "Automaticky ukládat každou minutu",
        "autosave_note": "Automatické ukládání funguje u pojmenovaných souborů.",
        "short_labels": "Zkrátit popisky statistik (Ř., SL., POZ.)",
        "minimize_terminal_after_start": "Po spuštění editoru minimalizovat terminál",
        "restore_open_files": "Po spuštění obnovit otevřené soubory",
        "cancel": "Zrušit",
        "apply": "Použít",
        "invalid_font_title": "Neplatná velikost písma",
        "invalid_font_message": "Zadej velikost písma od 9 do 28.",
        "invalid_tab_title": "Neplatná šířka tabulátoru",
        "invalid_tab_message": "Zadej šířku tabulátoru od 1 do 16.",
        "settings_applied": "Nastavení použito",
        "settings_load_error": "Nastavení se nepodařilo načíst: {error}",
        "settings_migration_error": "Nastavení se nepodařilo přesunout do Dokumentů: {error}",
        "settings_format_error": "Soubor s nastavením nemá platný formát.",
        "theme_error": "Uložený barevný motiv není podporovaný.",
        "font_size_error": "Uložená velikost písma není platná.",
        "word_wrap_error": "Uložená volba zalamování řádků není platná.",
        "auto_hide_scrollbars_error": "Uložená volba posuvníků není platná.",
        "language_error": "Uložený jazyk rozhraní není podporovaný.",
        "font_family_error": "Uložený typ písma není podporovaný.",
        "tab_width_error": "Uložená šířka tabulátoru není platná.",
        "line_numbers_error": "Uložená volba čísel řádků není platná.",
        "autosave_error": "Uložená volba automatického ukládání není platná.",
        "encoding_error": "Uložené kódování není podporované.",
        "short_labels_error": "Uložené zkrácené popisky nejsou platné.",
        "minimize_terminal_error": "Uložená volba minimalizace terminálu není platná.",
        "restore_open_files_error": "Uložená volba obnovy souborů není platná.",
        "open_files_error": "Uložený seznam otevřených souborů není platný.",
        "trusted_plugins_error": "Uložený seznam důvěryhodných pluginů není platný.",
        "settings_save_error": "Nastavení se nepodařilo uložit",
        "python_path_error": "Uložená cesta k Pythonu není platná.",
        "plugins_menu": "Pluginy",
        "plugin_manager_window": "Správce pluginů",
        "plugin_manager_header": "Správce pluginů",
        "plugin_manager_subtitle": "Správa důvěryhodných Python a Lua pluginů.",
        "plugin_name": "Plugin",
        "plugin_language": "Typ",
        "plugin_approval": "Schválení",
        "plugin_approved": "Schváleno",
        "plugin_needs_approval": "Vyžaduje schválení",
        "plugin_refresh": "Obnovit",
        "plugin_load_button": "Načíst",
        "plugin_float": "Plovoucí okno",
        "plugin_dock": "Ukotvit",
        "plugin_manager_close": "Zavřít",
        "plugin_manager_empty": "V této složce nejsou Python ani Lua pluginy.",
        "load_plugins": "Načíst / znovu načíst pluginy",
        "open_plugins_folder": "Otevřít složku pluginů",
        "plugin_trust_title": "Spustit místní pluginy?",
        "plugin_trust_message": (
            "Pluginy spouštějí kód s oprávněními tvého účtu. Spouštěj jen "
            "pluginy, kterým důvěřuješ. Schválit {count} nových nebo změněných pluginů:\n{names}"
        ),
        "plugin_no_files": "Nebyly nalezeny Python ani Lua pluginy ve složce:\n{path}",
        "plugin_load_summary": "Načteno pluginů: {count}.",
        "plugin_load_error_title": "Chyby při načítání pluginů",
        "plugin_load_error_item": "{name}: {error}",
        "plugin_error_title": "Chyba pluginu",
        "plugin_error_message": "Plugin {plugin} selhal:\n{error}",
        "lua_runtime_missing": (
            "Lua pluginy vyžadují Lupa. Restartuj NotepadX a vyber Python, "
            "ve kterém je Lupa dostupná, nebo nainstaluj kompatibilní "
            "předpřipravený balíček příkazem "
            "`python -m pip install --only-binary=:all: "
            "-r Source/requirements.txt`. Kompilace ze zdrojů je vypnutá. "
            "Stažení: https://pypi.org/project/lupa/"
        ),
        "light_theme": "Flashbang (světlý)",
        "dark_theme": "Tmavý",
        "block_count": "Blok {current} / {total}",
        "paged_marker": "[bloky]",
        "english": "Angličtina",
        "czech": "Čeština",
        "utf8": "UTF-8",
        "utf8_bom": "UTF-8 s BOM",
        "open_dialog_title": "Otevřít soubor",
        "text_files": "Textové a zdrojové soubory",
        "all_files": "Všechny soubory",
        "open_status": "Otevřeno: {path}",
        "open_paged_status": "Otevřeno po blocích: {path}",
        "new_status": "Nový soubor",
        "block_status": "Blok {current} / {total} · {path}",
        "loading_open_title": "Otevírání souboru",
        "loading_open": "Načítám a indexuji {name}…",
        "loading_block_title": "Načítání bloku",
        "loading_block": "Načítám blok {index}…",
        "loading_save_title": "Ukládání souboru",
        "loading_save": "Ukládám {name}…",
        "operation_error": "Operace se nepodařila",
        "page_store_error": "Aktuální blok se nepodařilo uložit",
        "save_error": "Soubor se nepodařilo uložit",
        "save_dialog_title": "Uložit soubor jako",
        "text_file": "Textový soubor",
        "saved_status": "Uloženo: {path}",
        "unsaved_title": "Neuložené změny",
        "confirm_close": "Chceš před zavřením uložit změny v souboru „{name}“?",
        "confirm_exit": "Chceš před ukončením uložit změny v souboru „{name}“?",
        "line_position": "Řádek {line} · Sloupec {column}",
        "line_position_short": "{line}:{column}",
        "settings_warning_title": "Nastavení editoru",
    },
}


class TextEditor:
    def __init__(self, root):
        self.root = root
        self.language = "en"
        self.root.title(TRANSLATIONS[self.language]["window_title"])
        self.root.geometry("1180x760")
        self.root.minsize(820, 520)
        if getattr(sys, "frozen", False):
            self.folder = os.path.join(
                os.path.expanduser("~"),
                "Documents",
                "NotepadX",
            )
        else:
            self.folder = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )
        self.plugins_folder = os.path.join(self.folder, "Plugins")
        self.project_folder = self.folder
        self.recent_files = []
        self.project_root_item = None
        self.project_populated_items = set()
        self.search_after_id = None
        self.search_match_index = None
        self.search_match_tab = None
        self.search_match_query = None
        self.markdown_preview_frame = None
        self.markdown_preview_text = None
        self.markdown_preview_title_label = None
        self.markdown_preview_after_id = None
        self.plugin_manager_panel = None
        self.plugin_manager_window = None
        self.plugin_manager_tree = None
        self.plugin_manager_mode = None
        self.plugin_panels = {}
        self.tabs = {}
        self.pending_file_paths = []
        self.open_files = []
        self.restore_open_files = False
        self.restoring_open_files = False
        self.loading = False
        self.font_size = 13
        self.font_family_options = self._available_font_families()
        self.font_family = (
            "Consolas"
            if "Consolas" in self.font_family_options
            else self.font_family_options[0] if self.font_family_options else "TkFixedFont"
        )
        self.tab_width = 4
        self.line_numbers = True
        self.autosave = False
        self.encoding = "utf-8"
        self.python_path = ""
        self.autosave_after_id = None
        self.word_wrap = False
        self.auto_hide_scrollbars = True
        self.short_labels = True
        self.minimize_terminal_after_start = True
        self.trusted_plugins = {}
        if os.name == "nt":
            self.root.iconbitmap(os.path.join(os.path.dirname(os.path.abspath(__file__)), "text_editor.ico"))

        self.themes = {
            "Flashbang": {
                "background": "#f5f7fb",
                "panel": "#edf1f7",
                "card": "#ffffff",
                "border": "#d7deea",
                "text_color": "#202737",
                "muted": "#687387",
                "accent": "#4f6df5",
                "accent_foreground": "#f7f9ff",
                "editor_background": "#fcfdff",
                "editor_selection": "#cbd8ff",
                "button_hover": "#e2e8f2",
                "button_pressed": "#d5deeb",
                "accent_hover": "#7187ff",
                "accent_pressed": "#3b58df",
                "tab_hover": "#e0e7f2",
                "scrollbar_trough": "#e7ebf2",
            },
            "Dark": {
                "background": "#10131a",
                "panel": "#181d27",
                "card": "#202735",
                "border": "#2b3445",
                "text_color": "#e9edf5",
                "muted": "#98a3b5",
                "accent": "#8ea6ff",
                "accent_foreground": "#111722",
                "editor_background": "#11151d",
                "editor_selection": "#344362",
                "button_hover": "#293346",
                "button_pressed": "#303b50",
                "accent_hover": "#a5b7ff",
                "accent_pressed": "#748de5",
                "tab_hover": "#222a38",
                "scrollbar_trough": "#151a23",
            },
        }
        self.theme_name = "Flashbang"
        self.settings_path = self._settings_path()
        self.settings_load_error = None
        self.settings_migration_source = None
        self._load_settings()
        self.restoring_open_files = self.restore_open_files and bool(self.open_files)
        self.root.title(self._t("window_title"))
        self._set_palette(self.theme_name)
        self.root.configure(bg=self.background)

        self._configure_style()
        self._create_menu()
        self.plugin_manager = PluginManager(
            self,
            self.plugins_folder,
            self.plugins_menu,
            self.plugin_menu_dynamic_start,
        )
        self._create_header()
        self._create_workspace()
        self._create_statusbar()

        self.root.bind("<Control-n>", lambda _event: self.new_file())
        self.root.bind("<Control-o>", lambda _event: self.open_file())
        self.root.bind("<Control-s>", lambda _event: self.save_file())
        self.root.bind("<Control-Shift-S>", lambda _event: self.save_as())
        self.root.bind("<Control-w>", lambda _event: self.close_current_tab())
        self.root.bind("<Control-plus>", lambda _event: self._adjust_zoom(1))
        self.root.bind("<Control-equal>", lambda _event: self._adjust_zoom(1))
        self.root.bind("<Control-minus>", lambda _event: self._adjust_zoom(-1))
        self.root.bind("<Control-0>", lambda _event: self._reset_zoom())
        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

        self.new_file()
        if self.settings_migration_source and self._save_settings():
            try:
                os.remove(self.settings_migration_source)
            except OSError as error:
                self.settings_load_error = self._t(
                    "settings_migration_error",
                    error=error,
                )
            else:
                self.settings_migration_source = None
        self._restore_open_files()
        self._schedule_autosave()
        if self.settings_load_error:
            self.root.after_idle(
                lambda: messagebox.showwarning(
                    self._t("settings_warning_title"),
                    self.settings_load_error,
                    parent=self.root,
                )
            )
        self.root.after_idle(self._load_plugins_on_startup)

    def _t(self, key, **values):
        return TRANSLATIONS[self.language][key].format(**values)

    def _available_font_families(self):
        available = {family.casefold(): family for family in tkfont.families(self.root)}
        candidates = (
            "Consolas",
            "Cascadia Code",
            "Cascadia Mono",
            "Courier New",
            "Lucida Console",
            "Segoe UI",
        )
        return [
            available[name.casefold()]
            for name in candidates
            if name.casefold() in available
        ] or ["TkFixedFont"]

    def _tab_stops(self):
        font = tkfont.Font(
            root=self.root,
            family=self.font_family,
            size=self.font_size,
        )
        return (font.measure(" " * self.tab_width),)

    def _configure_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TNotebook",
            background=self.background,
            borderwidth=0,
            tabmargins=(14, 8, 0, 0),
        )
        style.configure(
            "TNotebook.Tab",
            background=self.panel,
            foreground=self.muted,
            padding=(16, 10),
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.card), ("active", self.tab_hover)],
            foreground=[("selected", self.accent), ("active", self.text_color)],
        )
        style.configure(
            "Tool.TButton",
            background=self.card,
            foreground=self.text_color,
            bordercolor=self.border,
            lightcolor=self.card,
            darkcolor=self.card,
            padding=(12, 7),
            font=("Segoe UI", 10),
            relief="flat",
        )
        style.map(
            "Tool.TButton",
            background=[("pressed", self.button_pressed), ("active", self.button_hover)],
            foreground=[("disabled", self.muted), ("active", self.text_color)],
        )
        style.configure(
            "Accent.TButton",
            background=self.accent,
            foreground=self.accent_foreground,
            bordercolor=self.accent,
            lightcolor=self.accent,
            darkcolor=self.accent,
            padding=(13, 7),
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map(
            "Accent.TButton",
            background=[("pressed", self.accent_pressed), ("active", self.accent_hover)],
            foreground=[("active", self.accent_foreground)],
        )
        style.configure(
            "Theme.TCombobox",
            fieldbackground=self.card,
            background=self.card,
            foreground=self.text_color,
            arrowcolor=self.accent,
            bordercolor=self.border,
        )
        style.map(
            "Theme.TCombobox",
            fieldbackground=[("readonly", self.card)],
            foreground=[("readonly", self.text_color)],
        )
        style.configure(
            "Vertical.TScrollbar",
            background=self.card,
            troughcolor=self.scrollbar_trough,
            bordercolor=self.scrollbar_trough,
            arrowcolor=self.muted,
        )
        style.configure(
            "Horizontal.TScrollbar",
            background=self.card,
            troughcolor=self.scrollbar_trough,
            bordercolor=self.scrollbar_trough,
            arrowcolor=self.muted,
        )
        style.configure(
            "Plugin.Treeview",
            background=self.card,
            fieldbackground=self.card,
            foreground=self.text_color,
            rowheight=24,
            borderwidth=0,
        )
        style.configure(
            "Plugin.Treeview.Heading",
            background=self.panel,
            foreground=self.text_color,
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "PluginPanel.TLabel",
            background=self.card,
            foreground=self.text_color,
            font=("Segoe UI", 10),
        )
        style.map(
            "Plugin.Treeview",
            background=[("selected", self.accent)],
            foreground=[("selected", self.accent_foreground)],
        )

    def _create_menu(self):
        menu = tk.Menu(
            self.root,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        file_menu = tk.Menu(
            menu,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        file_menu.add_command(label=self._t("new_file"), accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label=self._t("open_file"), accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(
            label=self._t("open_folder"),
            accelerator="Ctrl+Shift+O",
            command=self.open_folder,
        )
        recent_menu = tk.Menu(
            file_menu,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        file_menu.add_cascade(label=self._t("open_recent"), menu=recent_menu)
        file_menu.add_separator()
        file_menu.add_command(label=self._t("save"), accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label=self._t("save_as"), accelerator="Ctrl+Shift+S", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label=self._t("close_tab"), accelerator="Ctrl+W", command=self.close_current_tab)
        file_menu.add_command(label=self._t("exit"), command=self.close_application)
        edit_menu = tk.Menu(
            menu,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        edit_menu.add_command(
            label=self._t("find"),
            accelerator="Ctrl+F",
            command=lambda: self._show_search_panel(replace=False),
        )
        edit_menu.add_command(
            label=self._t("find_replace"),
            accelerator="Ctrl+H",
            command=lambda: self._show_search_panel(replace=True),
        )
        settings_menu = tk.Menu(
            menu,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        settings_menu.add_command(
            label=self._t("editor_settings"),
            command=self.open_settings,
        )
        view_menu = tk.Menu(
            menu,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        view_menu.add_command(
            label=self._t("zoom_in"),
            accelerator="Ctrl++",
            command=lambda: self._adjust_zoom(1),
        )
        view_menu.add_command(
            label=self._t("zoom_out"),
            accelerator="Ctrl+-",
            command=lambda: self._adjust_zoom(-1),
        )
        view_menu.add_command(
            label=self._t("zoom_reset"),
            accelerator="Ctrl+0",
            command=self._reset_zoom,
        )
        view_menu.add_separator()
        view_menu.add_command(
            label=self._t("toggle_line_numbers"),
            command=self._toggle_line_numbers,
        )
        view_menu.add_command(
            label=self._t("toggle_word_wrap"),
            command=self._toggle_word_wrap,
        )
        view_menu.add_separator()
        view_menu.add_command(
            label=self._t("plugin_manager_window"),
            command=self._show_plugin_manager,
        )
        view_menu.add_separator()
        view_menu.add_command(
            label=self._t("toggle_project_explorer"),
            accelerator="Ctrl+B",
            command=self._toggle_project_explorer,
        )
        self.markdown_preview_var = tk.BooleanVar(master=self.root, value=False)
        view_menu.add_separator()
        view_menu.add_checkbutton(
            label=self._t("markdown_preview"),
            variable=self.markdown_preview_var,
            command=self._update_markdown_preview,
        )
        plugins_menu = tk.Menu(
            menu,
            tearoff=False,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.card,
            activeforeground=self.accent,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        plugins_menu.add_command(
            label=self._t("load_plugins"),
            command=self._load_plugins,
        )
        plugins_menu.add_command(
            label=self._t("open_plugins_folder"),
            command=self._open_plugins_folder,
        )
        plugins_menu.add_separator()
        menu.add_cascade(label=self._t("file_menu"), menu=file_menu)
        menu.add_cascade(label=self._t("edit_menu"), menu=edit_menu)
        menu.add_cascade(label=self._t("settings_menu"), menu=settings_menu)
        menu.add_cascade(label=self._t("view_menu"), menu=view_menu)
        menu.add_cascade(label=self._t("plugins_menu"), menu=plugins_menu)
        self.root.configure(menu=menu)
        self.menu = menu
        self.file_menu = file_menu
        self.edit_menu = edit_menu
        self.recent_menu = recent_menu
        self.settings_menu = settings_menu
        self.view_menu = view_menu
        self.markdown_preview_menu_index = view_menu.index("end")
        self.plugins_menu = plugins_menu
        self.plugin_menu_dynamic_start = plugins_menu.index("end") + 1
        self._refresh_recent_menu()

    def _refresh_recent_menu(self):
        if not hasattr(self, "recent_menu"):
            return
        self.recent_menu.delete(0, "end")
        if not self.recent_files:
            self.recent_menu.add_command(
                label=self._t("no_recent_files"),
                state="disabled",
            )
            return
        for path in self.recent_files[:12]:
            exists = os.path.isfile(path)
            label = f"{os.path.basename(path)} — {os.path.dirname(path)}"
            if not exists:
                label += self._t("missing_recent_file")
            self.recent_menu.add_command(
                label=label,
                state="normal" if exists else "disabled",
                command=lambda current=path: self._load_file(current),
            )

    def _record_recent_file(self, path):
        absolute_path = os.path.abspath(path)
        path_key = os.path.normcase(absolute_path)
        self.recent_files = [
            recent
            for recent in self.recent_files
            if os.path.normcase(os.path.abspath(recent)) != path_key
        ]
        self.recent_files.insert(0, absolute_path)
        self.recent_files = self.recent_files[:12]
        self._refresh_recent_menu()
        self._save_settings()

    def _create_header(self):
        header = tk.Frame(self.root, bg=self.panel, padx=16, pady=8)
        header.pack(fill="x")

        stats = tk.Frame(header, bg=self.panel)
        stats.pack(side="left")
        self.stat_title_labels = {}
        self.lines_label = self._stat(stats, "lines", "1")
        self.columns_label = self._stat(stats, "columns", "0")
        self.position_label = self._stat(stats, "position", "Line 1 · Column 1")

        actions = tk.Frame(header, bg=self.panel)
        actions.pack(side="right")
        self.new_button = ttk.Button(
            actions,
            text=self._t("new_button"),
            command=self.new_file,
            style="Tool.TButton",
        )
        self.new_button.pack(side="left", padx=(0, 7))
        self.open_button = ttk.Button(
            actions,
            text=self._t("open_button"),
            command=self.open_file,
            style="Tool.TButton",
        )
        self.open_button.pack(side="left", padx=(0, 7))
        self.save_button = ttk.Button(
            actions,
            text=self._t("save"),
            command=self.save_file,
            style="Accent.TButton",
        )
        self.save_button.pack(side="left")
        tk.Frame(self.root, bg=self.border, height=1).pack(fill="x")

    def _stat(self, parent, title_key, value):
        block = tk.Frame(
            parent,
            bg=self.card,
            padx=11,
            pady=6,
            highlightthickness=1,
            highlightbackground=self.border,
        )
        block.pack(side="left", padx=(9, 0))
        title_label = tk.Label(
            block,
            text=self._stat_title(title_key),
            bg=self.card,
            fg=self.muted,
            font=("Segoe UI", 8, "bold"),
        )
        title_label.pack(anchor="w")
        self.stat_title_labels[title_key] = title_label
        value_label = tk.Label(
            block,
            text=value,
            bg=self.card,
            fg=self.text_color,
            font=("Segoe UI", 10, "bold"),
        )
        value_label.pack(anchor="w", pady=(3, 0))
        return value_label

    def _stat_title(self, key):
        return self._t(f"{key}_short" if self.short_labels else key)

    def _create_workspace(self):
        self.workspace = ttk.Panedwindow(self.root, orient="horizontal")
        self.workspace.pack(fill="both", expand=True)
        self.project_panel = ttk.Frame(self.workspace)
        self.workspace.add(self.project_panel, weight=1)

        project_header = tk.Frame(self.project_panel, bg=self.panel, padx=10, pady=8)
        project_header.pack(fill="x")
        self.project_title_label = tk.Label(
            project_header,
            text=self._t("project_title"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9, "bold"),
        )
        self.project_title_label.pack(side="left")
        self.project_refresh_button = ttk.Button(
            project_header,
            text=self._t("refresh_project"),
            command=self._refresh_project_tree,
            style="Tool.TButton",
        )
        self.project_refresh_button.pack(side="right", padx=(5, 0))
        self.open_folder_button = ttk.Button(
            project_header,
            text=self._t("open_folder"),
            command=self.open_folder,
            style="Tool.TButton",
        )
        self.open_folder_button.pack(side="right")

        tree_frame = ttk.Frame(self.project_panel)
        tree_frame.pack(fill="both", expand=True)
        self.project_tree = ttk.Treeview(
            tree_frame,
            show="tree",
            style="Plugin.Treeview",
            selectmode="browse",
        )
        project_scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.project_tree.yview,
            style="Vertical.TScrollbar",
        )
        self.project_tree.configure(yscrollcommand=project_scrollbar.set)
        self.project_tree.pack(side="left", fill="both", expand=True)
        project_scrollbar.pack(side="right", fill="y")
        self.project_tree.bind("<<TreeviewOpen>>", self._on_project_tree_open)
        self.project_tree.bind("<Double-1>", self._on_project_tree_activate)
        self.project_tree.bind("<Return>", self._on_project_tree_activate_key)
        self._refresh_project_tree()

        self.editor_area = tk.Frame(self.workspace, bg=self.background)
        self.workspace.add(self.editor_area, weight=4)
        self._create_search_panel()
        self.editor_stack = ttk.Panedwindow(self.editor_area, orient="vertical")
        self.editor_stack.pack(fill="both", expand=True)
        self.notebook = ttk.Notebook(self.editor_stack)
        self.editor_stack.add(self.notebook, weight=4)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.notebook.bind("<Button-1>", self._on_tab_click, add="+")

    def open_folder(self):
        folder = filedialog.askdirectory(
            title=self._t("open_folder"),
            initialdir=self.project_folder,
            mustexist=True,
        )
        if folder:
            self.project_folder = os.path.abspath(folder)
            self._refresh_project_tree()
            self._save_settings()
            self._set_status(
                self._t("project_folder_status", path=self.project_folder)
            )

    def _refresh_project_tree(self):
        if not hasattr(self, "project_tree") or not self.project_tree.winfo_exists():
            return
        self.project_tree.delete(*self.project_tree.get_children())
        self.project_populated_items.clear()
        root_name = os.path.basename(os.path.normpath(self.project_folder))
        self.project_root_item = self.project_tree.insert(
            "",
            "end",
            text=root_name or self.project_folder,
            values=(self.project_folder, "directory"),
            open=True,
        )
        self._populate_project_tree(self.project_root_item, self.project_folder)

    def _populate_project_tree(self, item, path):
        if item in self.project_populated_items:
            return
        children = self.project_tree.get_children(item)
        if children:
            self.project_tree.delete(*children)
        try:
            with os.scandir(path) as directory:
                entries = []
                for entry in directory:
                    if entry.name in {".git", "__pycache__", ".venv", "node_modules"}:
                        continue
                    try:
                        is_directory = entry.is_dir(follow_symlinks=False)
                    except OSError:
                        continue
                    entries.append((not is_directory, entry.name.casefold(), entry, is_directory))
        except OSError:
            self.project_tree.insert(
                item,
                "end",
                text=self._t("project_folder_error", path=path),
                values=("", "message"),
            )
            if hasattr(self, "status_label"):
                self._set_status(self._t("project_folder_error", path=path))
            return

        self.project_populated_items.add(item)
        for _is_file, _name, entry, is_directory in sorted(
            entries,
            key=lambda value: (value[0], value[1]),
        ):
            child = self.project_tree.insert(
                item,
                "end",
                text=entry.name,
                values=(entry.path, "directory" if is_directory else "file"),
            )
            if is_directory:
                self.project_tree.insert(
                    child,
                    "end",
                    text="",
                    values=("", "placeholder"),
                )

    def _on_project_tree_open(self, _event=None):
        item = self.project_tree.focus()
        values = self.project_tree.item(item, "values")
        if len(values) >= 2 and values[1] == "directory":
            self._populate_project_tree(item, values[0])

    def _on_project_tree_activate(self, event=None):
        item = (
            self.project_tree.identify_row(event.y)
            if event is not None
            else self.project_tree.focus()
        )
        if not item:
            return "break"
        values = self.project_tree.item(item, "values")
        if len(values) < 2:
            return "break"
        path, kind = values
        if kind == "directory":
            if self.project_tree.item(item, "open"):
                self.project_tree.item(item, open=False)
            else:
                self._populate_project_tree(item, path)
                self.project_tree.item(item, open=True)
        elif kind == "file":
            self._load_file(path)
        return "break"

    def _on_project_tree_activate_key(self, _event=None):
        return self._on_project_tree_activate()

    def _open_file_initial_directory(self):
        initial_directory = self.project_folder
        if self.project_tree.winfo_exists():
            selection = self.project_tree.selection()
            if selection:
                values = self.project_tree.item(selection[0], "values")
                if len(values) >= 2:
                    path, kind = values[:2]
                    if kind == "directory":
                        initial_directory = path
                    elif kind == "file":
                        initial_directory = os.path.dirname(path)

        if os.path.isdir(initial_directory):
            return os.path.abspath(initial_directory)
        return os.path.abspath(self.project_folder)

    def _toggle_project_explorer(self):
        panes = self.workspace.panes()
        if str(self.project_panel) in panes:
            self.workspace.forget(self.project_panel)
        else:
            self.workspace.insert(0, self.project_panel, weight=1)

    def _toggle_project_explorer_hotkey(self):
        self._toggle_project_explorer()
        return "break"

    def _create_plugin_panel(self, plugin_name, title, manager):
        title = str(title).strip()
        if not title:
            raise ValueError("Plugin panel titles cannot be empty.")
        existing = self.plugin_panels.get(plugin_name)
        if existing and existing.exists():
            existing.set_title(title)
            existing.show()
            return existing
        if existing:
            self.plugin_panels.pop(plugin_name, None)

        container = tk.Frame(
            self.editor_stack,
            bg=self.panel,
            highlightthickness=1,
            highlightbackground=self.border,
        )
        header = tk.Frame(container, bg=self.panel, padx=10, pady=5)
        header.pack(fill="x")
        title_label = tk.Label(
            header,
            text=title,
            bg=self.panel,
            fg=self.text_color,
            font=("Segoe UI", 9, "bold"),
        )
        title_label.pack(side="left")
        ttk.Button(
            header,
            text="×",
            width=3,
            style="Tool.TButton",
            command=lambda name=plugin_name: self._close_plugin_panel(name),
        ).pack(side="right")
        content = tk.Frame(container, bg=self.card, padx=8, pady=6)
        content.pack(fill="both", expand=True)
        panel = PluginPanelAPI(
            self,
            manager,
            plugin_name,
            container,
            content,
            title_label,
        )
        self.plugin_panels[plugin_name] = panel
        self.editor_stack.add(container, weight=1)
        self.editor_stack.pane(container, weight=1)
        return panel

    def _show_plugin_panel(self, plugin_name):
        panel = self.plugin_panels.get(plugin_name)
        if not panel or not panel.exists():
            raise RuntimeError(f"Plugin panel {plugin_name!r} is closed.")
        if str(panel._container) not in self.editor_stack.panes():
            self.editor_stack.add(panel._container, weight=1)
        self.editor_stack.pane(panel._container, weight=1)

    def _close_plugin_panel(self, plugin_name):
        panel = self.plugin_panels.pop(plugin_name, None)
        if not panel:
            return
        container = panel._container
        if str(container) in self.editor_stack.panes():
            self.editor_stack.forget(container)
        if panel.exists():
            container.destroy()

    def _close_plugin_panels(self):
        for plugin_name in tuple(self.plugin_panels):
            self._close_plugin_panel(plugin_name)

    def _create_search_panel(self):
        self.search_panel = tk.Frame(
            self.editor_area,
            bg=self.panel,
            padx=12,
            pady=8,
            highlightthickness=1,
            highlightbackground=self.border,
        )
        find_row = tk.Frame(self.search_panel, bg=self.panel)
        find_row.pack(fill="x")
        self.find_label = tk.Label(
            find_row,
            text=self._t("find_label"),
            bg=self.panel,
            fg=self.text_color,
            font=("Segoe UI", 9),
        )
        self.find_label.pack(side="left", padx=(0, 8))
        self.search_query = tk.StringVar()
        self.search_query_entry = tk.Entry(
            find_row,
            textvariable=self.search_query,
            bg=self.card,
            fg=self.text_color,
            insertbackground=self.accent,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.border,
            highlightcolor=self.accent,
            font=("Segoe UI", 10),
        )
        self.search_query_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.previous_match_button = ttk.Button(
            find_row,
            text=self._t("previous_match"),
            command=lambda: self._move_search_match(-1),
            style="Tool.TButton",
        )
        self.previous_match_button.pack(side="left", padx=(8, 0))
        self.next_match_button = ttk.Button(
            find_row,
            text=self._t("next_match"),
            command=lambda: self._move_search_match(1),
            style="Tool.TButton",
        )
        self.next_match_button.pack(side="left", padx=(5, 0))
        self.search_count_label = tk.Label(
            find_row,
            text=self._t("search_none"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9),
            width=12,
        )
        self.search_count_label.pack(side="left", padx=10)
        self.match_case = tk.BooleanVar(value=False)
        self.match_case_check = tk.Checkbutton(
            find_row,
            text=self._t("match_case"),
            variable=self.match_case,
            command=self._on_search_options_changed,
            bg=self.panel,
            fg=self.text_color,
            activebackground=self.panel,
            activeforeground=self.text_color,
            selectcolor=self.card,
            font=("Segoe UI", 9),
            bd=0,
            highlightthickness=0,
        )
        self.match_case_check.pack(side="left", padx=(0, 8))
        self.close_search_button = ttk.Button(
            find_row,
            text="×",
            command=self._hide_search_panel,
            style="Tool.TButton",
            width=3,
        )
        self.close_search_button.pack(side="right")

        self.replace_row = tk.Frame(self.search_panel, bg=self.panel)
        self.replace_label = tk.Label(
            self.replace_row,
            text=self._t("replace_label"),
            bg=self.panel,
            fg=self.text_color,
            font=("Segoe UI", 9),
        )
        self.replace_label.pack(side="left", padx=(0, 8))
        self.replace_value = tk.StringVar()
        self.replace_entry = tk.Entry(
            self.replace_row,
            textvariable=self.replace_value,
            bg=self.card,
            fg=self.text_color,
            insertbackground=self.accent,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.border,
            highlightcolor=self.accent,
            font=("Segoe UI", 10),
        )
        self.replace_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.replace_one_button = ttk.Button(
            self.replace_row,
            text=self._t("replace_one"),
            command=self._replace_search_match,
            style="Tool.TButton",
        )
        self.replace_one_button.pack(side="left", padx=(8, 0))
        self.replace_all_button = ttk.Button(
            self.replace_row,
            text=self._t("replace_all"),
            command=self._replace_all_search_matches,
            style="Accent.TButton",
        )
        self.replace_all_button.pack(side="left", padx=(5, 0))

        self.search_query.trace_add("write", self._on_search_query_changed)
        self.search_query_entry.bind(
            "<Return>",
            lambda _event: self._move_search_match(1),
        )
        self.search_query_entry.bind(
            "<Shift-Return>",
            lambda _event: self._move_search_match(-1),
        )
        self.search_query_entry.bind(
            "<Escape>",
            lambda _event: self._hide_search_panel(),
        )
        self.replace_entry.bind(
            "<Return>",
            lambda _event: self._replace_search_match(),
        )
        self.replace_entry.bind(
            "<Escape>",
            lambda _event: self._hide_search_panel(),
        )

    def _configure_search_tags(self, editor):
        editor.tag_configure(
            "find_match",
            background=self.editor_selection,
            foreground=self.text_color,
        )
        editor.tag_configure(
            "find_current",
            background=self.accent,
            foreground=self.accent_foreground,
        )
        editor.tag_raise("find_current")

    def _show_find_hotkey(self, replace):
        self._show_search_panel(replace=replace)
        return "break"

    def _show_project_folder_hotkey(self):
        self.open_folder()
        return "break"

    def _show_search_panel(self, replace=False):
        tab = self._current_tab()
        if not tab:
            return
        if self.search_after_id:
            self.root.after_cancel(self.search_after_id)
            self.search_after_id = None
        self.search_panel.pack(side="bottom", fill="x")
        if replace:
            self.replace_row.pack(fill="x", pady=(7, 0))
        else:
            self.replace_row.pack_forget()
        if not self.search_query.get():
            try:
                selection = tab["editor"].get("sel.first", "sel.last")
            except tk.TclError:
                selection = ""
            if selection and "\n" not in selection:
                self.search_query.set(selection)
        self.search_query_entry.focus_set()
        self.search_query_entry.selection_range(0, "end")
        self._refresh_search_highlights()
        if tab["paged_document"]:
            self._set_status(self._t("search_scope_block"))

    def _hide_search_panel(self):
        if self.search_after_id:
            self.root.after_cancel(self.search_after_id)
            self.search_after_id = None
        self.search_panel.pack_forget()
        self.search_match_index = None
        self.search_match_tab = None
        self.search_match_query = None
        for tab in self.tabs.values():
            tab["editor"].tag_remove("find_match", "1.0", "end")
            tab["editor"].tag_remove("find_current", "1.0", "end")
        tab = self._current_tab()
        if tab:
            tab["editor"].focus_set()

    def _on_search_query_changed(self, *_args):
        self.search_match_index = None
        self.search_match_tab = None
        self.search_match_query = None
        self._queue_search_refresh()

    def _on_search_options_changed(self):
        self.search_match_index = None
        self.search_match_tab = None
        self.search_match_query = None
        self._queue_search_refresh()

    def _queue_search_refresh(self, *_args):
        if not self.search_panel.winfo_manager():
            return
        if self.search_after_id:
            self.root.after_cancel(self.search_after_id)
        self.search_after_id = self.root.after(120, self._refresh_search_highlights)

    def _find_matches(self, editor, query):
        if not query:
            return []
        matches = []
        start = "1.0"
        count = tk.IntVar(master=self.root)
        while editor.compare(start, "<", "end"):
            found = editor.search(
                query,
                start,
                stopindex="end",
                nocase=not self.match_case.get(),
                count=count,
            )
            if not found or count.get() <= 0:
                break
            end = editor.index(f"{found}+{count.get()}c")
            matches.append((found, end))
            start = end
        return matches

    def _apply_search_matches(self, tab, matches, current_index=None):
        editor = tab["editor"]
        editor.tag_remove("find_match", "1.0", "end")
        editor.tag_remove("find_current", "1.0", "end")
        for start, end in matches:
            editor.tag_add("find_match", start, end)
        if current_index is not None and 0 <= current_index < len(matches):
            start, end = matches[current_index]
            editor.tag_add("find_current", start, end)
            editor.see(start)
            editor.mark_set("insert", end)
            editor.tag_remove("sel", "1.0", "end")
            editor.tag_add("sel", start, end)
            self.search_count_label.configure(
                text=self._t(
                    "search_count",
                    current=current_index + 1,
                    total=len(matches),
                )
            )
        else:
            self.search_count_label.configure(
                text=(
                    self._t("search_matches", count=len(matches))
                    if matches
                    else self._t("search_none")
                )
            )
        editor.tag_raise("find_current")

    def _refresh_search_highlights(self):
        self.search_after_id = None
        tab = self._current_tab()
        if not tab or not self.search_panel.winfo_manager():
            return
        query = self.search_query.get()
        matches = self._find_matches(tab["editor"], query)
        current_index = None
        if (
            self.search_match_tab is tab
            and self.search_match_query == query
            and self.search_match_index is not None
            and self.search_match_index < len(matches)
        ):
            current_index = self.search_match_index
        self._apply_search_matches(tab, matches, current_index)

    def _move_search_match(self, direction):
        tab = self._current_tab()
        query = self.search_query.get()
        if not tab or not query:
            return "break"
        matches = self._find_matches(tab["editor"], query)
        if not matches:
            self.search_match_index = None
            self.search_match_tab = tab
            self.search_match_query = query
            self._apply_search_matches(tab, [])
            return "break"

        editor = tab["editor"]
        if (
            self.search_match_tab is tab
            and self.search_match_query == query
            and self.search_match_index is not None
            and self.search_match_index < len(matches)
        ):
            index = (self.search_match_index + direction) % len(matches)
        elif direction > 0:
            cursor = editor.index("insert")
            index = next(
                (
                    i
                    for i, (start, _end) in enumerate(matches)
                    if editor.compare(start, ">=", cursor)
                ),
                0,
            )
        else:
            cursor = editor.index("insert")
            index = next(
                (
                    i
                    for i in range(len(matches) - 1, -1, -1)
                    if editor.compare(matches[i][1], "<=", cursor)
                ),
                len(matches) - 1,
            )
        self.search_match_index = index
        self.search_match_tab = tab
        self.search_match_query = query
        self._apply_search_matches(tab, matches, index)
        return "break"

    def _replace_search_match(self):
        tab = self._current_tab()
        query = self.search_query.get()
        if not tab or not query:
            return "break"
        if (
            self.search_match_tab is not tab
            or self.search_match_query != query
            or self.search_match_index is None
        ):
            self._move_search_match(1)
        matches = self._find_matches(tab["editor"], query)
        if not matches:
            self._apply_search_matches(tab, [])
            return "break"
        index = min(self.search_match_index or 0, len(matches) - 1)
        start, end = matches[index]
        editor = tab["editor"]
        replacement = self.replace_value.get()
        editor.edit_separator()
        editor.delete(start, end)
        editor.insert(start, replacement)
        editor.edit_separator()
        editor.mark_set("insert", editor.index(f"{start}+{len(replacement)}c"))
        self.search_match_index = None
        self.search_match_tab = None
        self.search_match_query = None
        self._move_search_match(1)
        return "break"

    def _replace_all_search_matches(self):
        tab = self._current_tab()
        query = self.search_query.get()
        if not tab or not query:
            return "break"
        editor = tab["editor"]
        matches = self._find_matches(editor, query)
        if not matches:
            self._apply_search_matches(tab, [])
            return "break"
        replacement = self.replace_value.get()
        editor.edit_separator()
        for start, end in reversed(matches):
            editor.delete(start, end)
            editor.insert(start, replacement)
        editor.edit_separator()
        self.search_match_index = None
        self.search_match_tab = None
        self.search_match_query = None
        self._queue_search_refresh()
        self._set_status(self._t("search_replaced", count=len(matches)))
        return "break"

    def _on_tab_changed(self, _event=None):
        self._update_stats()
        self._update_page_controls()
        self._update_markdown_preview()
        if self.search_panel.winfo_manager():
            self.search_match_index = None
            self.search_match_tab = None
            self.search_match_query = None
            self._queue_search_refresh()

    def _is_markdown_tab(self, tab):
        if not tab or not tab["path"]:
            return False
        return os.path.splitext(tab["path"])[1].lower() in (".md", ".markdown")

    def _ensure_markdown_preview(self):
        if self.markdown_preview_frame and self.markdown_preview_frame.winfo_exists():
            return

        frame = tk.Frame(
            self.editor_stack,
            bg=self.panel,
            highlightbackground=self.border,
            highlightthickness=1,
        )
        header = tk.Frame(frame, bg=self.panel, padx=12, pady=6)
        header.pack(fill="x")
        self.markdown_preview_title_label = tk.Label(
            header,
            text=self._t("markdown_preview_title"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9, "bold"),
        )
        self.markdown_preview_title_label.pack(side="left")
        ttk.Button(
            header,
            text="×",
            width=3,
            style="Tool.TButton",
            command=self._close_markdown_preview,
        ).pack(side="right")

        content = tk.Frame(frame, bg=self.editor_background)
        content.pack(fill="both", expand=True)
        preview = tk.Text(
            content,
            wrap="word",
            state="disabled",
            bg=self.editor_background,
            fg=self.text_color,
            relief="flat",
            bd=0,
            padx=18,
            pady=12,
            font=(self.font_family, self.font_size),
        )
        scrollbar = ttk.Scrollbar(
            content,
            orient="vertical",
            command=preview.yview,
            style="Vertical.TScrollbar",
        )
        preview.configure(yscrollcommand=scrollbar.set)
        preview.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.markdown_preview_frame = frame
        self.markdown_preview_text = preview

    def _close_markdown_preview(self):
        self.markdown_preview_var.set(False)
        self._update_markdown_preview()

    def _update_markdown_preview(self, tab=None):
        active_tab = self._current_tab()
        if tab is not None and active_tab is not tab:
            return

        if self.markdown_preview_after_id:
            self.root.after_cancel(self.markdown_preview_after_id)
            self.markdown_preview_after_id = None

        if (
            not self.markdown_preview_var.get()
            or not self._is_markdown_tab(active_tab)
        ):
            if (
                self.markdown_preview_frame
                and str(self.markdown_preview_frame) in self.editor_stack.panes()
            ):
                self.editor_stack.forget(self.markdown_preview_frame)
            return

        self._ensure_markdown_preview()
        if str(self.markdown_preview_frame) not in self.editor_stack.panes():
            self.editor_stack.add(self.markdown_preview_frame, weight=1)
        self._render_markdown_preview(active_tab)

    def _queue_markdown_preview_refresh(self, tab):
        if (
            self._current_tab() is not tab
            or not self.markdown_preview_var.get()
            or not self._is_markdown_tab(tab)
        ):
            return
        if self.markdown_preview_after_id:
            self.root.after_cancel(self.markdown_preview_after_id)
        self.markdown_preview_after_id = self.root.after(
            180,
            lambda current=tab: self._render_markdown_preview(current),
        )

    def _render_markdown_preview(self, tab):
        self.markdown_preview_after_id = None
        if (
            self._current_tab() is not tab
            or not self.markdown_preview_var.get()
            or not self._is_markdown_tab(tab)
            or not self.markdown_preview_text
            or str(self.markdown_preview_frame) not in self.editor_stack.panes()
        ):
            return
        render_markdown(
            self.markdown_preview_text,
            tab["editor"].get("1.0", "end-1c"),
            self.font_family,
            self.font_size,
            self.themes[self.theme_name],
        )

    def _create_statusbar(self):
        status = tk.Frame(self.root, bg=self.panel, padx=16, pady=7)
        status.pack(fill="x", side="bottom")
        tk.Label(status, text="●", bg=self.panel, fg=self.accent, font=("Segoe UI", 8)).pack(side="left")
        self.status_label = tk.Label(
            status,
            text=self._t("ready"),
            bg=self.panel,
            fg=self.muted,
            anchor="w",
            padx=7,
            font=("Segoe UI", 9),
        )
        self.status_label.pack(side="left", fill="x", expand=True)
        self.page_label = tk.Label(
            status,
            text="",
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9),
        )
        self.previous_page_button = ttk.Button(
            status,
            text="‹",
            command=lambda: self._navigate_page(-1),
            style="Tool.TButton",
            width=3,
        )
        self.next_page_button = ttk.Button(
            status,
            text="›",
            command=lambda: self._navigate_page(1),
            style="Tool.TButton",
            width=3,
        )
        self.encoding_label = tk.Label(
            status,
            text=self._encoding_label(self.encoding),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9),
        )
        self.encoding_label.pack(side="right", padx=(14, 0))

    def open_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title(self._t("settings_title"))
        dialog.configure(bg=self.panel)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        content = tk.Frame(dialog, bg=self.panel, padx=22, pady=20)
        content.pack(fill="both", expand=True)
        tk.Label(
            content,
            text=self._t("settings_header"),
            bg=self.panel,
            fg=self.text_color,
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w")
        tk.Label(
            content,
            text=self._t("settings_subtitle"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(3, 18))

        font_size = tk.IntVar(value=self.font_size)
        tab_width = tk.IntVar(value=self.tab_width)
        theme_options = {
            self._theme_label(name): name
            for name in self.themes
        }
        theme_value = tk.StringVar(value=self._theme_label(self.theme_name))
        language_options = {
            self._t("english"): "en",
            self._t("czech"): "cs",
        }
        language_value = tk.StringVar(
            value=self._t("english") if self.language == "en" else self._t("czech")
        )
        encoding_options = {
            self._t("utf8"): "utf-8",
            self._t("utf8_bom"): "utf-8-sig",
        }
        encoding_value = tk.StringVar(value=self._t("utf8_bom") if self.encoding == "utf-8-sig" else self._t("utf8"))
        font_family = tk.StringVar(value=self.font_family)

        def add_row(label_key, variable, values=None, spinbox_range=None):
            row = tk.Frame(content, bg=self.panel)
            row.pack(fill="x", pady=(0, 9))
            tk.Label(
                row,
                text=self._t(label_key),
                bg=self.panel,
                fg=self.text_color,
                font=("Segoe UI", 10),
            ).pack(side="left")
            if spinbox_range:
                control = tk.Spinbox(
                    row,
                    from_=spinbox_range[0],
                    to=spinbox_range[1],
                    textvariable=variable,
                    width=6,
                    bg=self.card,
                    fg=self.text_color,
                    insertbackground=self.accent,
                    buttonbackground=self.card,
                    relief="flat",
                    bd=0,
                    highlightthickness=1,
                    highlightbackground=self.border,
                    highlightcolor=self.accent,
                    font=("Segoe UI", 10),
                )
            else:
                control = ttk.Combobox(
                    row,
                    textvariable=variable,
                    values=values,
                    state="readonly",
                    width=22,
                    style="Theme.TCombobox",
                )
            control.pack(side="right")
            return control

        font_size_input = add_row("font_size", font_size, spinbox_range=(9, 28))
        add_row("font_family", font_family, values=self.font_family_options)
        add_row("theme", theme_value, values=tuple(theme_options))
        add_row("language", language_value, values=tuple(language_options))
        add_row("tab_width", tab_width, spinbox_range=(1, 16))
        add_row("encoding", encoding_value, values=tuple(encoding_options))

        wrap = tk.BooleanVar(value=self.word_wrap)
        auto_hide_scrollbars = tk.BooleanVar(value=self.auto_hide_scrollbars)
        line_numbers = tk.BooleanVar(value=self.line_numbers)
        autosave = tk.BooleanVar(value=self.autosave)
        short_labels = tk.BooleanVar(value=self.short_labels)
        minimize_terminal = tk.BooleanVar(
            value=self.minimize_terminal_after_start
        )
        restore_open_files = tk.BooleanVar(value=self.restore_open_files)
        for label_key, variable in (
            ("word_wrap", wrap),
            ("auto_hide_scrollbars", auto_hide_scrollbars),
            ("line_numbers", line_numbers),
            ("autosave", autosave),
            ("short_labels", short_labels),
            ("minimize_terminal_after_start", minimize_terminal),
            ("restore_open_files", restore_open_files),
        ):
            tk.Checkbutton(
                content,
                text=self._t(label_key),
                variable=variable,
                bg=self.panel,
                fg=self.text_color,
                activebackground=self.panel,
                activeforeground=self.text_color,
                selectcolor=self.card,
                font=("Segoe UI", 10),
                bd=0,
                highlightthickness=0,
            ).pack(anchor="w", pady=(2, 5))
        tk.Label(
            content,
            text=self._t("autosave_note"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(0, 14))

        buttons = tk.Frame(content, bg=self.panel)
        buttons.pack(fill="x")
        ttk.Button(
            buttons,
            text=self._t("cancel"),
            command=dialog.destroy,
            style="Tool.TButton",
        ).pack(side="right", padx=(8, 0))

        def apply_settings():
            try:
                new_font_size = int(font_size.get())
                new_tab_width = int(tab_width.get())
            except (tk.TclError, ValueError):
                messagebox.showerror(
                    self._t("invalid_font_title"),
                    self._t("invalid_font_message"),
                    parent=dialog,
                )
                return
            if not 9 <= new_font_size <= 28:
                messagebox.showerror(
                    self._t("invalid_font_title"),
                    self._t("invalid_font_message"),
                    parent=dialog,
                )
                return
            if not 1 <= new_tab_width <= 16:
                messagebox.showerror(
                    self._t("invalid_tab_title"),
                    self._t("invalid_tab_message"),
                    parent=dialog,
                )
                return

            theme_name = theme_options[theme_value.get()]
            self._apply_theme(theme_name)
            self.language = language_options[language_value.get()]
            self.font_size = new_font_size
            self.font_family = font_family.get()
            self.tab_width = new_tab_width
            self.word_wrap = wrap.get()
            self.auto_hide_scrollbars = auto_hide_scrollbars.get()
            self.line_numbers = line_numbers.get()
            self.autosave = autosave.get()
            self.short_labels = short_labels.get()
            self.minimize_terminal_after_start = minimize_terminal.get()
            self.restore_open_files = restore_open_files.get()
            self.encoding = encoding_options[encoding_value.get()]
            for tab in self.tabs.values():
                tab["editor"].configure(
                    font=(self.font_family, self.font_size),
                    wrap="word" if self.word_wrap else "none",
                    tabs=self._tab_stops(),
                )
                self._schedule_scrollbar_update(tab)
                if self.line_numbers:
                    tab["line_numbers"].grid()
                else:
                    tab["line_numbers"].grid_remove()
                tab["gutter_font"].configure(
                    family=self.font_family,
                    size=self.font_size,
                )
                if not tab["path"]:
                    tab["encoding"] = self.encoding
            self.root.update_idletasks()
            for tab in self.tabs.values():
                self._draw_line_numbers(tab)
            dialog.destroy()
            self._update_localized_widgets()
            self._save_settings()
            self._schedule_autosave()
            self._set_status(self._t("settings_applied"))

        ttk.Button(
            buttons,
            text=self._t("apply"),
            command=apply_settings,
            style="Accent.TButton",
        ).pack(side="right")
        font_size_input.focus_set()

    def _set_palette(self, theme_name):
        self.theme_name = theme_name
        for name, value in self.themes[theme_name].items():
            setattr(self, name, value)

    def _settings_path(self):
        return os.path.join(self.folder, "settings.json")

    def _sync_launcher_settings(self):
        settings_path = os.environ.get(
            "NOTEPADX_LAUNCHER_SETTINGS",
            os.path.join(self.folder, "launcher-settings.json"),
        )
        if not os.path.isfile(settings_path):
            return None

        try:
            with open(settings_path, "r", encoding="utf-8") as settings_file:
                settings = json.load(settings_file)
            if not isinstance(settings, dict):
                return ValueError(
                    "launcher-settings.json must contain a JSON object."
                )
            settings["language"] = self.language
            settings["minimize_terminal_after_start"] = (
                self.minimize_terminal_after_start
            )
            with open(settings_path, "w", encoding="utf-8") as settings_file:
                json.dump(settings, settings_file, ensure_ascii=False, indent=2)
                settings_file.write("\n")
        except (OSError, json.JSONDecodeError) as error:
            return error
        return None

    def _legacy_settings_path(self):
        if os.name == "nt":
            config_root = os.environ.get("APPDATA") or os.path.expanduser("~")
        else:
            config_root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
        return os.path.join(config_root, "PoznamkovyEditor", "settings.json")

    def _load_settings(self):
        settings_path = self.settings_path
        try:
            with open(settings_path, "r", encoding="utf-8") as settings_file:
                settings = json.load(settings_file)
        except FileNotFoundError:
            settings_path = self._legacy_settings_path()
            if os.path.normcase(os.path.abspath(settings_path)) == os.path.normcase(
                os.path.abspath(self.settings_path)
            ):
                return
            try:
                with open(settings_path, "r", encoding="utf-8") as settings_file:
                    settings = json.load(settings_file)
            except FileNotFoundError:
                return
            except (OSError, json.JSONDecodeError) as error:
                self.settings_load_error = self._t("settings_load_error", error=error)
                return
        except (OSError, json.JSONDecodeError) as error:
            self.settings_load_error = self._t("settings_load_error", error=error)
            return

        if not isinstance(settings, dict):
            self.settings_load_error = self._t("settings_format_error")
            return
        if settings_path != self.settings_path:
            self.settings_migration_source = settings_path

        python_path = settings.get("python", self.python_path)
        if isinstance(python_path, str):
            self.python_path = python_path
        else:
            self.settings_load_error = self._t("python_path_error")

        language = settings.get("language", self.language)
        if isinstance(language, str) and language in TRANSLATIONS:
            self.language = language
        else:
            self.settings_load_error = self._t("language_error")

        theme_name = settings.get("theme", "Flashbang")
        if not isinstance(theme_name, str) or theme_name not in self.themes:
            self.settings_load_error = self._t("theme_error")
        else:
            self.theme_name = theme_name

        font_size = settings.get("font_size", self.font_size)
        if type(font_size) is int and 9 <= font_size <= 28:
            self.font_size = font_size
        else:
            self.settings_load_error = self._t("font_size_error")

        font_family = settings.get("font_family", self.font_family)
        if isinstance(font_family, str) and font_family in self.font_family_options:
            self.font_family = font_family
        else:
            self.settings_load_error = self._t("font_family_error")

        tab_width = settings.get("tab_width", self.tab_width)
        if type(tab_width) is int and 1 <= tab_width <= 16:
            self.tab_width = tab_width
        else:
            self.settings_load_error = self._t("tab_width_error")

        word_wrap = settings.get("word_wrap", self.word_wrap)
        if isinstance(word_wrap, bool):
            self.word_wrap = word_wrap
        else:
            self.settings_load_error = self._t("word_wrap_error")

        auto_hide_scrollbars = settings.get(
            "auto_hide_scrollbars",
            self.auto_hide_scrollbars,
        )
        if isinstance(auto_hide_scrollbars, bool):
            self.auto_hide_scrollbars = auto_hide_scrollbars
        else:
            self.settings_load_error = self._t("auto_hide_scrollbars_error")

        line_numbers = settings.get("line_numbers", self.line_numbers)
        if isinstance(line_numbers, bool):
            self.line_numbers = line_numbers
        else:
            self.settings_load_error = self._t("line_numbers_error")

        autosave = settings.get("autosave", self.autosave)
        if isinstance(autosave, bool):
            self.autosave = autosave
        else:
            self.settings_load_error = self._t("autosave_error")

        encoding = settings.get("encoding", self.encoding)
        if encoding in ("utf-8", "utf-8-sig"):
            self.encoding = encoding
        else:
            self.settings_load_error = self._t("encoding_error")

        short_labels = settings.get("short_labels", self.short_labels)
        if isinstance(short_labels, bool):
            self.short_labels = short_labels
        else:
            self.settings_load_error = self._t("short_labels_error")

        minimize_terminal = settings.get(
            "minimize_terminal_after_start",
            self.minimize_terminal_after_start,
        )
        if isinstance(minimize_terminal, bool):
            self.minimize_terminal_after_start = minimize_terminal
        else:
            self.settings_load_error = self._t("minimize_terminal_error")

        restore_open_files = settings.get(
            "restore_open_files",
            self.restore_open_files,
        )
        if isinstance(restore_open_files, bool):
            self.restore_open_files = restore_open_files
        else:
            self.settings_load_error = self._t("restore_open_files_error")

        open_files = settings.get("open_files", self.open_files)
        if isinstance(open_files, list) and all(
            isinstance(path, str) and path for path in open_files
        ):
            unique_paths = []
            seen_paths = set()
            for path in open_files:
                absolute_path = os.path.abspath(path)
                path_key = os.path.normcase(absolute_path)
                if path_key not in seen_paths:
                    unique_paths.append(absolute_path)
                    seen_paths.add(path_key)
            self.open_files = unique_paths
        else:
            self.settings_load_error = self._t("open_files_error")

        trusted_plugins = settings.get("trusted_plugins", self.trusted_plugins)
        if isinstance(trusted_plugins, dict) and all(
            isinstance(name, str)
            and isinstance(fingerprint, str)
            and len(fingerprint) == 64
            and all(character in "0123456789abcdef" for character in fingerprint)
            for name, fingerprint in trusted_plugins.items()
        ):
            self.trusted_plugins = trusted_plugins
        else:
            self.settings_load_error = self._t("trusted_plugins_error")

        project_folder = settings.get("project_folder", self.project_folder)
        if isinstance(project_folder, str) and os.path.isdir(project_folder):
            self.project_folder = os.path.abspath(project_folder)
        else:
            self.settings_load_error = self._t("project_folder_setting_error")

        recent_files = settings.get("recent_files", self.recent_files)
        if isinstance(recent_files, list) and all(
            isinstance(path, str) and path for path in recent_files
        ):
            self.recent_files = [
                os.path.abspath(path) for path in recent_files[:12]
            ]
        else:
            self.settings_load_error = self._t("recent_files_error")

    def _save_settings(self):
        open_files = []
        if self.restore_open_files:
            if self.restoring_open_files:
                open_files = list(self.open_files)
            else:
                candidates = [
                    tab["path"]
                    for tab in self.tabs.values()
                    if tab["path"]
                ]
                candidates.extend(self.pending_file_paths)
                seen_paths = set()
                for path in candidates:
                    absolute_path = os.path.abspath(path)
                    path_key = os.path.normcase(absolute_path)
                    if path_key not in seen_paths:
                        open_files.append(absolute_path)
                        seen_paths.add(path_key)
        self.open_files = open_files
        settings = {
            "theme": self.theme_name,
            "font_size": self.font_size,
            "font_family": self.font_family,
            "tab_width": self.tab_width,
            "word_wrap": self.word_wrap,
            "line_numbers": self.line_numbers,
            "autosave": self.autosave,
            "encoding": self.encoding,
            "language": self.language,
            "python": self.python_path,
            "short_labels": self.short_labels,
            "minimize_terminal_after_start": self.minimize_terminal_after_start,
            "restore_open_files": self.restore_open_files,
            "open_files": open_files,
            "trusted_plugins": self.trusted_plugins,
            "auto_hide_scrollbars": self.auto_hide_scrollbars,
            "project_folder": self.project_folder,
            "recent_files": self.recent_files[:12],
        }
        try:
            os.makedirs(os.path.dirname(self.settings_path), exist_ok=True)
            with open(self.settings_path, "w", encoding="utf-8") as settings_file:
                json.dump(settings, settings_file, ensure_ascii=False, indent=2)
            launcher_settings_error = self._sync_launcher_settings()
            if launcher_settings_error:
                messagebox.showerror(
                    self._t("settings_save_error"),
                    str(launcher_settings_error),
                    parent=self.root,
                )
                return False
            return True
        except OSError as error:
            messagebox.showerror(
                self._t("settings_save_error"),
                str(error),
                parent=self.root,
            )
            return False

    def _theme_label(self, theme_name):
        return self._t("light_theme") if theme_name == "Flashbang" else self._t("dark_theme")

    def _apply_theme(self, theme_name):
        old_palette = self.themes[self.theme_name]
        new_palette = self.themes[theme_name]
        color_changes = {
            old_palette[key]: new_palette[key]
            for key in old_palette
        }
        self._set_palette(theme_name)
        self.root.configure(bg=self.background)
        self._configure_style()

        menu_colors = {
            "bg": self.panel,
            "fg": self.text_color,
            "activebackground": self.card,
            "activeforeground": self.accent,
        }
        self.menu.configure(**menu_colors)
        for menu in (
            self.file_menu,
            self.edit_menu,
            self.recent_menu,
            self.settings_menu,
            self.view_menu,
            self.plugins_menu,
        ):
            menu.configure(**menu_colors)

        color_options = (
            "background",
            "foreground",
            "activebackground",
            "activeforeground",
            "selectbackground",
            "selectforeground",
            "selectcolor",
            "insertbackground",
            "buttonbackground",
            "highlightbackground",
            "highlightcolor",
        )
        for widget in self._walk_widgets(self.root):
            if isinstance(widget, ttk.Widget):
                continue
            available_options = widget.keys()
            for option in color_options:
                if option in available_options:
                    replacement = color_changes.get(str(widget.cget(option)))
                    if replacement:
                        widget.configure(**{option: replacement})
        for tab in self.tabs.values():
            self._configure_search_tags(tab["editor"])

    def _walk_widgets(self, parent):
        for widget in parent.winfo_children():
            yield widget
            yield from self._walk_widgets(widget)

    def _set_status(self, message):
        self.status_label.configure(text=message)

    def _encoding_label(self, encoding):
        return self._t("utf8_bom") if encoding == "utf-8-sig" else self._t("utf8")

    def _update_localized_widgets(self):
        self.root.title(self._t("window_title"))
        self.new_button.configure(text=self._t("new_button"))
        self.open_button.configure(text=self._t("open_button"))
        self.save_button.configure(text=self._t("save"))
        self.project_title_label.configure(text=self._t("project_title"))
        self.project_refresh_button.configure(text=self._t("refresh_project"))
        self.open_folder_button.configure(text=self._t("open_folder"))
        self.menu.entryconfigure(0, label=self._t("file_menu"))
        self.menu.entryconfigure(1, label=self._t("edit_menu"))
        self.menu.entryconfigure(2, label=self._t("settings_menu"))
        self.menu.entryconfigure(3, label=self._t("view_menu"))
        self.menu.entryconfigure(4, label=self._t("plugins_menu"))
        for index, key in (
            (0, "new_file"),
            (1, "open_file"),
            (2, "open_folder"),
            (3, "open_recent"),
            (5, "save"),
            (6, "save_as"),
            (8, "close_tab"),
            (9, "exit"),
        ):
            self.file_menu.entryconfigure(index, label=self._t(key))
        self.edit_menu.entryconfigure(0, label=self._t("find"))
        self.edit_menu.entryconfigure(1, label=self._t("find_replace"))
        self.settings_menu.entryconfigure(
            0,
            label=self._t("editor_settings"),
        )
        for index, key in (
            (0, "zoom_in"),
            (1, "zoom_out"),
            (2, "zoom_reset"),
            (4, "toggle_line_numbers"),
            (5, "toggle_word_wrap"),
            (7, "plugin_manager_window"),
            (9, "toggle_project_explorer"),
        ):
            self.view_menu.entryconfigure(index, label=self._t(key))
        self.view_menu.entryconfigure(
            self.markdown_preview_menu_index,
            label=self._t("markdown_preview"),
        )
        if self.markdown_preview_title_label and self.markdown_preview_title_label.winfo_exists():
            self.markdown_preview_title_label.configure(
                text=self._t("markdown_preview_title")
            )
        self.plugins_menu.entryconfigure(0, label=self._t("load_plugins"))
        self.plugins_menu.entryconfigure(1, label=self._t("open_plugins_folder"))
        self._refresh_recent_menu()
        self.find_label.configure(text=self._t("find_label"))
        self.previous_match_button.configure(text=self._t("previous_match"))
        self.next_match_button.configure(text=self._t("next_match"))
        self.match_case_check.configure(text=self._t("match_case"))
        self.replace_label.configure(text=self._t("replace_label"))
        self.replace_one_button.configure(text=self._t("replace_one"))
        self.replace_all_button.configure(text=self._t("replace_all"))
        if self.search_panel.winfo_manager():
            self._refresh_search_highlights()
        for key, widget in getattr(self, "plugin_manager_widgets", {}).items():
            if widget.winfo_exists():
                widget.configure(text=self._t(key))
        if self.plugin_manager_tree and self.plugin_manager_tree.winfo_exists():
            self._refresh_plugin_manager_list()
        for key in ("lines", "columns", "position"):
            self.stat_title_labels[key].configure(text=self._stat_title(key))
        for tab in self.tabs.values():
            self._refresh_tab_title(tab)
        self.encoding_label.configure(text=self._encoding_label(self.encoding))
        self._update_page_controls()
        self._update_markdown_preview()
        self._update_stats()
        tab = self._current_tab()
        if tab:
            if tab["path"]:
                key = "open_paged_status" if tab["paged_document"] else "open_status"
                self._set_status(self._t(key, path=tab["path"]))
            else:
                self._set_status(self._t("new_status"))

    def _schedule_autosave(self):
        if self.autosave_after_id:
            self.root.after_cancel(self.autosave_after_id)
            self.autosave_after_id = None
        if self.autosave:
            self.autosave_after_id = self.root.after(60_000, self._run_autosave)

    def _adjust_zoom(self, amount):
        new_size = min(28, max(9, self.font_size + amount))
        if new_size == self.font_size:
            return
        self.font_size = new_size
        for tab in self.tabs.values():
            tab["editor"].configure(
                font=(self.font_family, self.font_size),
                tabs=self._tab_stops(),
            )
            tab["gutter_font"].configure(
                family=self.font_family,
                size=self.font_size,
            )
            self._draw_line_numbers(tab)
        self._save_settings()
        self._set_status(self._t("zoom_status", size=self.font_size))

    def _reset_zoom(self):
        self._adjust_zoom(13 - self.font_size)

    def _toggle_line_numbers(self):
        self.line_numbers = not self.line_numbers
        for tab in self.tabs.values():
            if self.line_numbers:
                tab["line_numbers"].grid()
            else:
                tab["line_numbers"].grid_remove()
            self._draw_line_numbers(tab)
        self._save_settings()

    def _toggle_word_wrap(self):
        self.word_wrap = not self.word_wrap
        for tab in self.tabs.values():
            tab["editor"].configure(
                wrap="word" if self.word_wrap else "none",
            )
            self._schedule_scrollbar_update(tab)
        self._save_settings()

    def _show_plugin_manager(self):
        if self.plugin_manager_mode == "floating":
            self.plugin_manager_window.deiconify()
            self.plugin_manager_window.lift()
            return
        if self.plugin_manager_mode == "docked":
            return
        self._create_docked_plugin_manager()

    def _create_docked_plugin_manager(self):
        self.plugin_manager_mode = "docked"
        panel, tree = self._build_plugin_manager_panel(self.workspace)
        self.plugin_manager_panel = panel
        self.plugin_manager_tree = tree
        self.workspace.add(panel, weight=1)
        self._refresh_plugin_manager_list()

    def _create_floating_plugin_manager(self):
        window = tk.Toplevel(self.root)
        window.title(self._t("plugin_manager_window"))
        window.geometry("420x340")
        window.minsize(320, 250)
        window.configure(bg=self.background)
        window.protocol("WM_DELETE_WINDOW", self._close_plugin_manager)
        self.plugin_manager_mode = "floating"
        self.plugin_manager_window = window
        panel, tree = self._build_plugin_manager_panel(window)
        self.plugin_manager_panel = panel
        self.plugin_manager_tree = tree
        panel.pack(fill="both", expand=True)
        self._refresh_plugin_manager_list()

    def _build_plugin_manager_panel(self, parent):
        panel = tk.Frame(parent, bg=self.panel, padx=10, pady=10)
        title = tk.Label(
            panel,
            text=self._t("plugin_manager_header"),
            bg=self.panel,
            fg=self.text_color,
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        )
        title.pack(fill="x")
        subtitle = tk.Label(
            panel,
            text=self._t("plugin_manager_subtitle"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
        )
        subtitle.pack(fill="x", pady=(3, 8))

        toolbar = tk.Frame(panel, bg=self.panel)
        toolbar.pack(fill="x", pady=(0, 8))
        refresh_button = ttk.Button(
            toolbar,
            text=self._t("plugin_refresh"),
            command=self._refresh_plugin_manager_list,
            style="Tool.TButton",
        )
        refresh_button.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 4),
            pady=(0, 4),
        )
        load_button = ttk.Button(
            toolbar,
            text=self._t("plugin_load_button"),
            command=self._load_plugins_from_manager,
            style="Tool.TButton",
        )
        load_button.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(4, 0),
            pady=(0, 4),
        )
        mode_key = (
            "plugin_float"
            if self.plugin_manager_mode == "docked"
            else "plugin_dock"
        )
        mode_button = ttk.Button(
            toolbar,
            text=self._t(mode_key),
            command=self._float_plugin_manager
            if self.plugin_manager_mode == "docked"
            else self._dock_plugin_manager,
            style="Tool.TButton",
        )
        mode_button.grid(row=1, column=0, sticky="ew", padx=(0, 4))
        close_button = ttk.Button(
            toolbar,
            text=self._t("plugin_manager_close"),
            command=self._close_plugin_manager,
            style="Tool.TButton",
        )
        close_button.grid(row=1, column=1, sticky="ew", padx=(4, 0))
        toolbar.columnconfigure(0, weight=1)
        toolbar.columnconfigure(1, weight=1)

        table_frame = tk.Frame(panel, bg=self.panel)
        table_frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(
            table_frame,
            columns=("language", "approval"),
            show="tree headings",
            style="Plugin.Treeview",
            selectmode="browse",
        )
        tree.heading("#0", text=self._t("plugin_name"))
        tree.heading("language", text=self._t("plugin_language"))
        tree.heading("approval", text=self._t("plugin_approval"))
        tree.column("#0", width=140, minwidth=100, stretch=True)
        tree.column("language", width=60, minwidth=50, stretch=False)
        tree.column("approval", width=120, minwidth=90, stretch=True)
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview,
        )
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        empty_label = tk.Label(
            panel,
            text=self._t("plugin_manager_empty"),
            bg=self.panel,
            fg=self.muted,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.plugin_manager_widgets = {
            "plugin_manager_header": title,
            "plugin_manager_subtitle": subtitle,
            "plugin_manager_empty": empty_label,
            "plugin_refresh": refresh_button,
            "plugin_load_button": load_button,
            mode_key: mode_button,
            "plugin_manager_close": close_button,
        }
        return panel, tree

    def _refresh_plugin_manager_list(self):
        tree = self.plugin_manager_tree
        if tree is None or not tree.winfo_exists():
            return
        tree.heading("#0", text=self._t("plugin_name"))
        tree.heading("language", text=self._t("plugin_language"))
        tree.heading("approval", text=self._t("plugin_approval"))
        tree.delete(*tree.get_children())
        try:
            plugins = self.plugin_manager.available_plugins()
            for plugin_path in plugins:
                fingerprint = hashlib.sha256(
                    plugin_path.read_bytes()
                ).hexdigest()
                approval_key = (
                    "plugin_approved"
                    if self.trusted_plugins.get(plugin_path.name) == fingerprint
                    else "plugin_needs_approval"
                )
                tree.insert(
                    "",
                    "end",
                    iid=plugin_path.name,
                    text=plugin_path.name,
                    values=(
                        plugin_path.suffix[1:].upper(),
                        self._t(approval_key),
                    ),
                )
        except OSError as error:
            messagebox.showerror(
                self._t("plugin_error_title"),
                str(error),
                parent=self.root,
            )
            return
        empty_label = self.plugin_manager_widgets.get("plugin_manager_empty")
        if empty_label and empty_label.winfo_exists():
            if plugins:
                empty_label.pack_forget()
            else:
                empty_label.pack(fill="x", pady=(8, 0))

    def _load_plugins_from_manager(self):
        self._load_plugins()
        self._refresh_plugin_manager_list()

    def _float_plugin_manager(self):
        if self.plugin_manager_mode != "docked":
            return
        self.workspace.forget(self.plugin_manager_panel)
        self.plugin_manager_panel.destroy()
        self.plugin_manager_panel = None
        self.plugin_manager_tree = None
        self._create_floating_plugin_manager()

    def _dock_plugin_manager(self):
        if self.plugin_manager_mode != "floating":
            return
        self.plugin_manager_window.destroy()
        self.plugin_manager_window = None
        self.plugin_manager_panel = None
        self.plugin_manager_tree = None
        self._create_docked_plugin_manager()

    def _close_plugin_manager(self):
        if self.plugin_manager_mode == "docked":
            self.workspace.forget(self.plugin_manager_panel)
            self.plugin_manager_panel.destroy()
        elif self.plugin_manager_mode == "floating":
            self.plugin_manager_window.destroy()
        self.plugin_manager_panel = None
        self.plugin_manager_window = None
        self.plugin_manager_tree = None
        self.plugin_manager_mode = None
        self.plugin_manager_widgets = {}

    def _load_plugins_on_startup(self):
        if self.plugin_manager.available_plugins():
            self._load_plugins()

    def _load_plugins(self):
        plugins = self.plugin_manager.available_plugins()
        if not plugins:
            self.plugin_manager.clear()
            self._refresh_plugin_manager_list()
            messagebox.showinfo(
                self._t("plugins_menu"),
                self._t("plugin_no_files", path=self.plugins_folder),
                parent=self.root,
            )
            return
        fingerprints = {}
        try:
            for plugin_path in plugins:
                fingerprints[plugin_path.name] = hashlib.sha256(
                    plugin_path.read_bytes()
                ).hexdigest()
        except OSError as error:
            messagebox.showerror(
                self._t("plugin_error_title"),
                str(error),
                parent=self.root,
            )
            return
        untrusted_plugins = [
            plugin_path.name
            for plugin_path in plugins
            if self.trusted_plugins.get(plugin_path.name)
            != fingerprints[plugin_path.name]
        ]
        if untrusted_plugins:
            trusted = messagebox.askyesno(
                self._t("plugin_trust_title"),
                self._t(
                    "plugin_trust_message",
                    count=len(untrusted_plugins),
                    names="\n".join(untrusted_plugins),
                ),
                parent=self.root,
            )
            if not trusted:
                self._refresh_plugin_manager_list()
                return
            self.trusted_plugins.update(
                {
                    name: fingerprints[name]
                    for name in untrusted_plugins
                }
            )
            self._save_settings()

        loaded, errors = self.plugin_manager.load_all()
        self._refresh_plugin_manager_list()
        self._set_status(self._t("plugin_load_summary", count=loaded))
        if errors:
            details = "\n".join(
                self._t("plugin_load_error_item", name=name, error=error)
                for name, error in errors
            )
            messagebox.showwarning(
                self._t("plugin_load_error_title"),
                details,
                parent=self.root,
            )

    def _open_plugins_folder(self):
        try:
            os.makedirs(self.plugins_folder, exist_ok=True)
            if os.name == "nt":
                os.startfile(self.plugins_folder)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", self.plugins_folder])
            else:
                subprocess.Popen(["xdg-open", self.plugins_folder])
        except OSError as error:
            messagebox.showerror(
                self._t("plugin_error_title"),
                str(error),
                parent=self.root,
            )

    def _emit_plugin_event(self, event_name, tab):
        self.plugin_manager.emit(event_name, tab)

    def _plugin_replace_text(self, text, selection_only=False):
        tab = self._current_tab()
        if not tab:
            raise RuntimeError("There is no active document.")
        editor = tab["editor"]
        if selection_only:
            try:
                start, end = editor.index("sel.first"), editor.index("sel.last")
            except tk.TclError:
                return
        else:
            start, end = "1.0", "end-1c"
        tab["suppress_plugin_change"] = True
        editor.delete(start, end)
        editor.insert(start, text)
        editor.mark_set("insert", start)
        editor.focus_set()

    def _plugin_insert_text(self, text):
        tab = self._current_tab()
        if not tab:
            raise RuntimeError("There is no active document.")
        tab["suppress_plugin_change"] = True
        tab["editor"].insert("insert", text)
        tab["editor"].focus_set()

    def _run_autosave(self):
        self.autosave_after_id = None
        if self.loading:
            self.autosave_after_id = self.root.after(5_000, self._run_autosave)
            return
        self._autosave_next(list(self.tabs.values()), 0)

    def _autosave_next(self, tabs, index):
        while index < len(tabs):
            tab = tabs[index]
            if not tab["dirty"] or not tab["path"]:
                index += 1
                continue
            if tab["paged_document"]:
                self._write_file(
                    tab,
                    tab["path"],
                    on_success=lambda: self._autosave_next(tabs, index + 1),
                    on_error=lambda: self._autosave_next(tabs, index + 1),
                )
                return
            self._write_file(tab, tab["path"])
            index += 1
        self._schedule_autosave()

    def _on_editor_scroll(self, tab, first, last):
        tab["vertical"].set(first, last)
        self._draw_line_numbers(tab)
        self._schedule_scrollbar_update(tab)

    def _on_editor_horizontal_scroll(self, tab, first, last):
        tab["horizontal"].set(first, last)
        self._schedule_scrollbar_update(tab)

    def _schedule_scrollbar_update(self, tab):
        if tab.get("scrollbar_update_id") is not None:
            return
        tab["scrollbar_update_id"] = self.root.after_idle(
            lambda current=tab: self._update_scrollbar_visibility(current)
        )

    def _update_scrollbar_visibility(self, tab):
        tab["scrollbar_update_id"] = None
        if not tab["frame"].winfo_exists():
            return

        editor = tab["editor"]
        first_x, last_x = editor.xview()
        first_y, last_y = editor.yview()
        tab["horizontal"].set(first_x, last_x)
        tab["vertical"].set(first_y, last_y)

        if self.auto_hide_scrollbars:
            horizontal_needed = (
                not self.word_wrap
                and (first_x > 0.001 or last_x < 0.999)
            )
            vertical_needed = first_y > 0.001 or last_y < 0.999
        else:
            horizontal_needed = not self.word_wrap
            vertical_needed = True

        if horizontal_needed:
            if tab["horizontal"].winfo_manager() != "grid":
                tab["horizontal"].grid()
        else:
            tab["horizontal"].grid_remove()

        if vertical_needed:
            if tab["vertical"].winfo_manager() != "grid":
                tab["vertical"].grid()
        else:
            tab["vertical"].grid_remove()

    def _draw_line_numbers(self, tab):
        gutter = tab["line_numbers"]
        if not self.line_numbers or not gutter.winfo_ismapped():
            return
        editor = tab["editor"]
        document = tab["paged_document"]
        if document:
            total_lines = sum(page.newline_count for page in document.pages) + 1
            row_offset = sum(
                page.newline_count
                for page in document.pages[:tab["page_index"]]
            )
        else:
            total_lines = int(editor.index("end-1c").split(".")[0])
            row_offset = 0

        font = tab["gutter_font"]
        width = font.measure("9" * len(str(max(1, total_lines)))) + 14
        gutter.configure(width=width)
        gutter.delete("all")
        first_line = int(editor.index("@0,0").split(".")[0])
        last_line = int(
            editor.index(f"@0,{max(0, editor.winfo_height() - 1)}").split(".")[0]
        )
        for line in range(first_line, last_line + 1):
            bounds = editor.dlineinfo(f"{line}.0")
            if bounds:
                _x, y, _line_width, height, _baseline = bounds
                gutter.create_text(
                    width - 6,
                    y + height / 2,
                    text=str(row_offset + line),
                    anchor="e",
                    font=font,
                    fill=self.muted,
                )

    def _run_background_task(self, title, initial_message, task, on_success, on_error=None):
        self.loading = True
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.configure(bg=self.panel)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.protocol("WM_DELETE_WINDOW", lambda: None)

        content = tk.Frame(dialog, bg=self.panel, padx=24, pady=20)
        content.pack(fill="both", expand=True)
        message = tk.Label(
            content,
            text=initial_message,
            bg=self.panel,
            fg=self.text_color,
            font=("Segoe UI", 10),
        )
        message.pack(anchor="w", pady=(0, 12))
        progress = ttk.Progressbar(content, mode="determinate", maximum=100, length=340)
        progress.pack(fill="x")
        dialog.grab_set()
        dialog.update_idletasks()

        events = queue.Queue()
        progress_lock = threading.Lock()
        latest_progress = [0, 0]

        def report_progress(completed, total):
            with progress_lock:
                latest_progress[0] = completed
                latest_progress[1] = total

        def run():
            try:
                result = task(report_progress)
            except Exception as error:
                events.put(("error", error))
            else:
                events.put(("success", result))

        threading.Thread(target=run, daemon=True).start()

        def poll():
            try:
                event = events.get_nowait()
            except queue.Empty:
                with progress_lock:
                    completed, total = latest_progress
                if total:
                    percent = min(100, completed * 100 / total)
                    progress.configure(value=percent)
                    message.configure(text=f"{initial_message}  {percent:.0f}%")
                self.root.after(60, poll)
                return

            dialog.grab_release()
            dialog.destroy()
            self.loading = False
            if event[0] == "error":
                messagebox.showerror(
                    self._t("operation_error"),
                    str(event[1]),
                    parent=self.root,
                )
                if on_error:
                    on_error()
                return
            on_success(event[1])

        self.root.after(60, poll)

    def _update_page_controls(self):
        tab = self._current_tab()
        document = tab.get("paged_document") if tab else None
        if not document:
            self.page_label.configure(text="")
            self.previous_page_button.configure(state="disabled")
            self.next_page_button.configure(state="disabled")
            self.page_label.pack_forget()
            self.previous_page_button.pack_forget()
            self.next_page_button.pack_forget()
            return

        if not self.page_label.winfo_manager():
            self.page_label.pack(side="right", padx=(8, 8))
            self.previous_page_button.pack(side="right")
            self.next_page_button.pack(side="right", padx=(0, 4))
        page_index = tab["page_index"]
        self.page_label.configure(
            text=self._t(
                "block_count",
                current=page_index + 1,
                total=len(document.pages),
            )
        )
        self.previous_page_button.configure(
            state="normal" if page_index > 0 and not self.loading else "disabled"
        )
        self.next_page_button.configure(
            state="normal"
            if page_index < len(document.pages) - 1 and not self.loading
            else "disabled"
        )

    def _current_tab(self):
        selected = self.notebook.select()
        return self.tabs.get(selected)

    def _tab_title(self, tab):
        name = os.path.basename(tab["path"]) if tab["path"] else self._t("new_file")
        marker = "* " if tab["dirty"] else ""
        if not tab["path"]:
            name = self._t("new_file")
        paged = f" {self._t('paged_marker')}" if tab.get("paged_document") else ""
        return f"{marker}{name}{paged}  ×"

    def _refresh_tab_title(self, tab):
        self.notebook.tab(tab["frame"], text=self._tab_title(tab))

    def new_file(self):
        frame = tk.Frame(self.notebook, bg=self.background)
        line_numbers = tk.Canvas(
            frame,
            width=48,
            bg=self.panel,
            highlightthickness=0,
            bd=0,
        )
        editor = tk.Text(
            frame,
            undo=True,
            wrap="word" if self.word_wrap else "none",
            bg=self.editor_background,
            fg=self.text_color,
            insertbackground=self.accent,
            selectbackground=self.editor_selection,
            selectforeground=self.text_color,
            relief="flat",
            bd=0,
            padx=22,
            pady=18,
            font=(self.font_family, self.font_size),
            tabs=self._tab_stops(),
            spacing1=2,
            spacing3=2,
        )
        self._configure_search_tags(editor)
        vertical = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=editor.yview,
            style="Vertical.TScrollbar",
        )
        horizontal = ttk.Scrollbar(frame, orient="horizontal", command=editor.xview)
        editor.configure(xscrollcommand=horizontal.set)
        if self.line_numbers:
            line_numbers.grid(row=0, column=0, sticky="ns")
        editor.grid(row=0, column=1, sticky="nsew")
        vertical.grid(row=0, column=2, sticky="ns")
        horizontal.grid(row=1, column=1, sticky="ew")
        if self.word_wrap:
            horizontal.grid_remove()
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

        tab = {
            "frame": frame,
            "editor": editor,
            "horizontal": horizontal,
            "line_numbers": line_numbers,
            "path": None,
            "dirty": False,
            "paged_document": None,
            "page_index": 0,
            "page_dirty": False,
            "stats_dirty": True,
            "stats_line_count": 1,
            "stats_longest_line": 0,
            "vertical": vertical,
            "encoding": self.encoding,
            "scrollbar_update_id": None,
        }
        tab["gutter_font"] = tkfont.Font(root=self.root, font=editor.cget("font"))
        self.tabs[str(frame)] = tab
        self.notebook.add(frame, text=self._tab_title(tab))
        self.notebook.select(frame)
        vertical.configure(command=lambda *args, current=tab: self._scroll_page_window(current, *args))
        editor.configure(
            xscrollcommand=lambda first, last, current=tab: self._on_editor_horizontal_scroll(
                current, first, last
            ),
            yscrollcommand=lambda first, last, current=tab: self._on_editor_scroll(
                current, first, last
            )
        )
        editor.bind(
            "<Configure>",
            lambda _event, current=tab: self._schedule_scrollbar_update(current),
            add="+",
        )
        editor.bind(
            "<Control-f>",
            lambda _event: self._show_find_hotkey(replace=False),
            add="+",
        )
        editor.bind(
            "<Control-h>",
            lambda _event: self._show_find_hotkey(replace=True),
            add="+",
        )
        editor.bind(
            "<Control-Shift-o>",
            lambda _event: self._show_project_folder_hotkey(),
            add="+",
        )
        editor.bind(
            "<Control-b>",
            lambda _event: self._toggle_project_explorer_hotkey(),
            add="+",
        )
        editor.bind("<<Modified>>", lambda _event, current=tab: self._on_modified(current))
        editor.bind("<KeyRelease>", self._update_stats)
        editor.bind("<ButtonRelease-1>", self._update_stats)
        editor.bind("<FocusIn>", self._update_stats)
        editor.bind(
            "<MouseWheel>",
            lambda event, current=tab: self._page_mousewheel(current, event),
            add="+",
        )
        editor.bind(
            "<Next>",
            lambda event, current=tab: self._page_keyscroll(current, 1, event),
            add="+",
        )
        editor.bind(
            "<Prior>",
            lambda event, current=tab: self._page_keyscroll(current, -1, event),
            add="+",
        )
        editor.edit_modified(False)
        editor.focus_set()
        self._update_stats()
        self._update_page_controls()
        self._schedule_scrollbar_update(tab)
        self._set_status(self._t("new_status"))

    def open_file(self):
        paths = filedialog.askopenfilenames(
            title=self._t("open_dialog_title"),
            initialdir=self._open_file_initial_directory(),
            filetypes=[
                (
                    self._t("text_files"),
                    "*.txt *.py *.md *.markdown *.json *.html *.css *.js *.java *.kt *.rs *.sh *.xml *.csv",
                ),
                (self._t("all_files"), "*.*"),
            ],
        )
        for path in paths:
            self._load_file(path)

    def _load_file(self, path):
        self.pending_file_paths.append(path)
        self._start_next_file_load()

    def _restore_open_files(self):
        if not self.restore_open_files or not self.open_files:
            return
        self.restoring_open_files = True
        self.pending_file_paths.extend(self.open_files)
        self._start_next_file_load()

    def _start_next_file_load(self):
        if self.loading:
            return
        while self.pending_file_paths:
            absolute_path = os.path.abspath(self.pending_file_paths.pop(0))
            existing = next(
                (
                    tab
                    for tab in self.tabs.values()
                    if tab["path"]
                    and os.path.normcase(tab["path"]) == os.path.normcase(absolute_path)
                ),
                None,
            )
            if existing:
                self.notebook.select(existing["frame"])
                self._record_recent_file(absolute_path)
                self._set_status(self._t("open_status", path=absolute_path))
                continue

            self._run_background_task(
                self._t("loading_open_title"),
                self._t("loading_open", name=os.path.basename(absolute_path)),
                lambda report, file_path=absolute_path: scan_file(file_path, report),
                lambda result, file_path=absolute_path: self._finish_open_file(
                    file_path, result
                ),
                on_error=self._start_next_file_load,
            )
            return
        if self.restoring_open_files:
            self.restoring_open_files = False
            self._save_settings()

    def _finish_open_file(self, path, result):
        tab = self._current_tab()
        if not (
            self.restoring_open_files
            and tab
            and not tab["path"]
            and not tab["dirty"]
            and not tab["editor"].get("1.0", "end-1c")
        ):
            self.new_file()
            tab = self._current_tab()
        tab["editor"].insert("1.0", result.content)
        tab["editor"].edit_reset()
        tab["editor"].edit_modified(False)
        tab["path"] = path
        tab["encoding"] = result.encoding
        tab["dirty"] = False
        tab["paged_document"] = result.document
        tab["page_index"] = 0
        tab["page_dirty"] = False
        tab["stats_dirty"] = True
        if result.document:
            _, tab["page_max_columns"] = measure_text_stats(result.content)
        self._refresh_tab_title(tab)
        self._update_stats()
        self._update_page_controls()
        self._update_markdown_preview(tab)
        self._record_recent_file(path)
        if result.document:
            self._set_status(self._t("open_paged_status", path=path))
        else:
            self._set_status(self._t("open_status", path=path))
        self._emit_plugin_event("open", tab)
        self._start_next_file_load()

    def _store_current_page(self, tab):
        if not tab["paged_document"] or not tab["page_dirty"]:
            return
        content = tab["editor"].get("1.0", "end-1c")
        tab["paged_document"].replace_page(tab["page_index"], content)
        tab["page_dirty"] = False

    def _navigate_page(self, offset, tab=None):
        tab = tab or self._current_tab()
        if not tab or not tab["paged_document"] or self.loading:
            return
        target = tab["page_index"] + offset
        if not 0 <= target < len(tab["paged_document"].pages):
            return

        try:
            self._store_current_page(tab)
        except (OSError, UnicodeError) as error:
            messagebox.showerror(
                self._t("page_store_error"),
                str(error),
                parent=self.root,
            )
            return
        document = tab["paged_document"]

        def read_page(report):
            content = document.read_page(target)
            report(len(content), len(content))
            return content

        def show_page(content):
            editor = tab["editor"]
            editor.configure(state="normal")
            editor.delete("1.0", "end")
            editor.insert("1.0", content)
            editor.edit_reset()
            editor.edit_modified(False)
            tab["page_index"] = target
            tab["page_dirty"] = False
            _, tab["page_max_columns"] = measure_text_stats(content)
            editor.mark_set("insert", "end-1c" if offset < 0 else "1.0")
            editor.see("insert")
            self._update_stats()
            self._update_page_controls()
            self._update_markdown_preview(tab)
            self._set_status(
                self._t(
                    "block_status",
                    current=target + 1,
                    total=len(document.pages),
                    path=tab["path"],
                )
            )

        self._run_background_task(
            self._t("loading_block_title"),
            self._t("loading_block", index=target + 1),
            read_page,
            show_page,
        )

    def _scroll_page_window(self, tab, *args):
        editor = tab["editor"]
        if not tab["paged_document"] or not args:
            editor.yview(*args)
            return
        if args[0] == "moveto":
            fraction = float(args[1])
            if fraction >= 1 and tab["page_index"] < len(tab["paged_document"].pages) - 1:
                self._navigate_page(1, tab)
            elif fraction <= 0 and tab["page_index"] > 0:
                self._navigate_page(-1, tab)
            else:
                editor.yview(*args)
            return
        editor.yview(*args)
        first, last = editor.yview()
        if int(args[1]) > 0 and last >= 0.999:
            self._navigate_page(1, tab)
        elif int(args[1]) < 0 and first <= 0.001:
            self._navigate_page(-1, tab)

    def _page_mousewheel(self, tab, event):
        document = tab["paged_document"]
        if not document:
            return None
        first, last = tab["editor"].yview()
        if event.delta < 0 and last >= 0.999 and tab["page_index"] < len(document.pages) - 1:
            self._navigate_page(1, tab)
            return "break"
        if event.delta > 0 and first <= 0.001 and tab["page_index"] > 0:
            self._navigate_page(-1, tab)
            return "break"
        return None

    def _page_keyscroll(self, tab, offset, _event):
        document = tab["paged_document"]
        if not document:
            return None
        first, last = tab["editor"].yview()
        if offset > 0 and last >= 0.999 and tab["page_index"] < len(document.pages) - 1:
            self._navigate_page(1, tab)
            return "break"
        if offset < 0 and first <= 0.001 and tab["page_index"] > 0:
            self._navigate_page(-1, tab)
            return "break"
        return None

    def save_file(self):
        tab = self._current_tab()
        if not tab:
            return False
        if not tab["path"]:
            return self.save_as(tab)
        return self._write_file(tab, tab["path"])

    def save_as(self, tab=None):
        tab = tab or self._current_tab()
        if not tab:
            return False
        path = filedialog.asksaveasfilename(
            title=self._t("save_dialog_title"),
            initialdir=os.path.dirname(tab["path"]) if tab["path"] else self.project_folder,
            initialfile=os.path.basename(tab["path"]) if tab["path"] else "",
            defaultextension=".txt",
            filetypes=[
                (self._t("text_file"), "*.txt *.md *.markdown"),
                (self._t("all_files"), "*.*"),
            ],
        )
        if not path:
            return False
        return self._write_file(tab, path)

    def _write_file(self, tab, path, on_success=None, on_error=None):
        document = tab["paged_document"]
        if document:
            self._emit_plugin_event("save", tab)
            try:
                self._store_current_page(tab)
            except (OSError, UnicodeError) as error:
                messagebox.showerror(self._t("save_error"), str(error), parent=self.root)
                if on_error:
                    on_error()
                return False
            absolute_path = os.path.abspath(path)

            def finish_save(_size):
                tab["path"] = absolute_path
                tab["encoding"] = document.encoding
                tab["dirty"] = False
                tab["page_dirty"] = False
                tab["editor"].edit_modified(False)
                self._refresh_tab_title(tab)
                self._update_stats()
                self._set_status(self._t("saved_status", path=absolute_path))
                self.encoding_label.configure(text=self._encoding_label(tab["encoding"]))
                self._record_recent_file(absolute_path)
                self._update_markdown_preview(tab)
                if on_success:
                    on_success()

            self._run_background_task(
                self._t("loading_save_title"),
                self._t("loading_save", name=os.path.basename(absolute_path)),
                lambda report: document.save_to(absolute_path, report),
                finish_save,
                on_error=on_error,
            )
            return False

        self._emit_plugin_event("save", tab)
        try:
            with open(path, "w", encoding=tab["encoding"], newline="") as file:
                file.write(tab["editor"].get("1.0", "end-1c"))
        except OSError as error:
            messagebox.showerror(self._t("save_error"), str(error), parent=self.root)
            if on_error:
                on_error()
            return False
        tab["path"] = os.path.abspath(path)
        tab["dirty"] = False
        tab["editor"].edit_modified(False)
        self._refresh_tab_title(tab)
        self._record_recent_file(tab["path"])
        self._set_status(self._t("saved_status", path=tab["path"]))
        self._update_markdown_preview(tab)
        if on_success:
            on_success()
        return True

    def _on_modified(self, tab):
        if not tab["editor"].edit_modified():
            tab.pop("suppress_plugin_change", None)
            return
        tab["editor"].edit_modified(False)
        emit_change = not tab.pop("suppress_plugin_change", False)
        tab["dirty"] = True
        tab["stats_dirty"] = True
        if tab["paged_document"]:
            tab["page_dirty"] = True
            local_line_count = int(tab["editor"].index("end-1c").split(".")[0])
            tab["paged_document"].pages[tab["page_index"]].newline_count = (
                local_line_count - 1
            )
            if tab.get("stats_after_id"):
                self.root.after_cancel(tab["stats_after_id"])
            tab["stats_after_id"] = self.root.after(
                350,
                lambda current=tab: self._refresh_page_max(current),
            )
        self._refresh_tab_title(tab)
        self._update_stats()
        self._queue_markdown_preview_refresh(tab)
        if self.search_panel.winfo_manager() and self._current_tab() is tab:
            self.search_match_index = None
            self.search_match_tab = None
            self.search_match_query = None
            self._queue_search_refresh()
        if emit_change:
            self._emit_plugin_event("change", tab)

    def _refresh_page_max(self, tab):
        tab["stats_after_id"] = None
        if not any(current is tab for current in self.tabs.values()) or not tab["paged_document"]:
            return
        content = tab["editor"].get("1.0", "end-1c")
        _, tab["page_max_columns"] = measure_text_stats(content)
        if self._current_tab() is tab:
            self._update_stats()

    def close_current_tab(self):
        tab = self._current_tab()
        if tab:
            self._close_tab(tab)

    def _close_tab(self, tab):
        if tab["dirty"]:
            name = os.path.basename(tab["path"]) if tab["path"] else self._t("new_file")
            answer = messagebox.askyesnocancel(
                self._t("unsaved_title"),
                self._t("confirm_close", name=name),
                parent=self.root,
            )
            if answer is None:
                return False
            if answer:
                if tab["paged_document"]:
                    self._write_file(
                        tab,
                        tab["path"],
                        on_success=lambda current=tab: self._finish_close_tab(current),
                    )
                    return False
                saved = (
                    self.save_as(tab)
                    if not tab["path"]
                    else self._write_file(tab, tab["path"])
                )
                if not saved:
                    return False
        self._finish_close_tab(tab)
        return True

    def _finish_close_tab(self, tab):
        if tab.get("stats_after_id"):
            self.root.after_cancel(tab["stats_after_id"])
        if tab.get("scrollbar_update_id"):
            self.root.after_cancel(tab["scrollbar_update_id"])
        if tab["paged_document"]:
            tab["paged_document"].close()
        self.notebook.forget(tab["frame"])
        self.tabs.pop(str(tab["frame"]), None)
        if not self.tabs:
            self.new_file()
        else:
            self._update_stats()
            self._update_page_controls()
        self._save_settings()

    def _on_tab_click(self, event):
        if self.notebook.identify(event.x, event.y) not in ("label", "padding"):
            return
        try:
            index = self.notebook.index(f"@{event.x},{event.y}")
        except tk.TclError:
            return
        style = ttk.Style(self.root)
        font_name = style.lookup("TNotebook.Tab", "font") or "TkDefaultFont"
        font = tkfont.Font(root=self.root, font=font_name)
        padding = style.lookup("TNotebook.Tab", "padding")
        margins = style.lookup("TNotebook", "tabmargins")
        horizontal_padding = int(padding[0]) if isinstance(padding, (tuple, list)) else 16
        left_margin = int(margins[0]) if isinstance(margins, (tuple, list)) else 0
        tab_left = left_margin

        for tab_index, tab_id in enumerate(self.notebook.tabs()):
            title = self.notebook.tab(tab_id, "text")
            text_left = tab_left + horizontal_padding
            close_left = text_left + font.measure(title[:-3])
            close_right = text_left + font.measure(title)
            if tab_index == index and close_left - 1 <= event.x <= close_right + 1:
                tab = self.tabs.get(tab_id)
                if tab:
                    self._close_tab(tab)
                    return "break"
            tab_left += font.measure(title) + horizontal_padding * 2

    def close_application(self):
        if self.loading:
            return
        self._close_application_from(list(self.tabs.values()), 0)

    def _close_application_from(self, tabs, index):
        while index < len(tabs):
            tab = tabs[index]
            if not tab["dirty"]:
                index += 1
                continue
            name = os.path.basename(tab["path"]) if tab["path"] else self._t("new_file")
            answer = messagebox.askyesnocancel(
                self._t("unsaved_title"),
                self._t("confirm_exit", name=name),
                parent=self.root,
            )
            if answer is None:
                return
            if not answer:
                index += 1
                continue
            if tab["paged_document"]:
                self._write_file(
                    tab,
                    tab["path"],
                    on_success=lambda: self._close_application_from(tabs, index + 1),
                )
                return
            saved = (
                self.save_as(tab)
                if not tab["path"]
                else self._write_file(tab, tab["path"])
            )
            if not saved:
                return
            index += 1

        for tab in tabs:
            if tab["paged_document"]:
                tab["paged_document"].close()
            if tab.get("scrollbar_update_id"):
                self.root.after_cancel(tab["scrollbar_update_id"])
        if self.search_after_id:
            self.root.after_cancel(self.search_after_id)
            self.search_after_id = None
        self.root.destroy()

    def _update_stats(self, _event=None):
        tab = self._current_tab()
        if not tab:
            return
        editor = tab["editor"]
        row, column = map(int, editor.index("insert").split("."))
        if tab["paged_document"]:
            document = tab["paged_document"]
            local_line_count = int(editor.index("end-1c").split(".")[0])
            document.pages[tab["page_index"]].newline_count = local_line_count - 1
            row_offset = sum(
                page.newline_count
                for page in document.pages[:tab["page_index"]]
            )
            row += row_offset
            line_count = sum(page.newline_count for page in document.pages) + 1
            current_line = editor.get(f"{row - row_offset}.0", f"{row - row_offset}.end")
            longest_line = max(tab.get("page_max_columns", 0), len(current_line))
        else:
            if tab["stats_dirty"]:
                content = editor.get("1.0", "end-1c")
                (
                    tab["stats_line_count"],
                    tab["stats_longest_line"],
                ) = measure_text_stats(content)
                tab["stats_dirty"] = False
            line_count = tab["stats_line_count"]
            longest_line = tab["stats_longest_line"]
        self.position_label.configure(
            text=self._t(
                "line_position_short" if self.short_labels else "line_position",
                line=row,
                column=column + 1,
            )
        )
        self.lines_label.configure(text=str(line_count))
        self.columns_label.configure(text=str(longest_line))
        self.encoding_label.configure(
            text=self._encoding_label(tab.get("encoding", self.encoding))
        )
        self._draw_line_numbers(tab)


if __name__ == "__main__":
    if os.name == "nt":
        import ctypes

        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except (AttributeError, OSError):
            ctypes.windll.user32.SetProcessDPIAware()
    application = tk.Tk()
    TextEditor(application)
    application.mainloop()
