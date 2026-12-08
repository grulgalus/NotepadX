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

from paged_file import scan_file
from plugin_manager import PluginManager


TRANSLATIONS = {
    "en": {
        "window_title": "NotepadX",
        "tagline": "SIMPLE. CLEAR. YOUR WAY.",
        "file_menu": "File",
        "settings_menu": "Settings",
        "view_menu": "View",
        "editor_settings": "Editor settings",
        "zoom_in": "Zoom in",
        "zoom_out": "Zoom out",
        "zoom_reset": "Reset zoom",
        "zoom_status": "Font size: {size} pt",
        "toggle_line_numbers": "Toggle line numbers",
        "toggle_word_wrap": "Toggle word wrap",
        "new_file": "New file",
        "open_file": "Open file…",
        "save": "Save",
        "save_as": "Save as…",
        "close_tab": "Close tab",
        "exit": "Exit",
        "new_button": "＋  New",
        "open_button": "Open",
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
        "line_numbers": "Show line numbers",
        "autosave": "Auto-save every minute",
        "autosave_note": "Auto-save works for files that already have a name.",
        "short_labels": "Use short status labels (LN, COL., POS.)",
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
        "language_error": "The saved interface language is not supported.",
        "font_family_error": "The saved font family is not supported.",
        "tab_width_error": "The saved tab width is invalid.",
        "line_numbers_error": "The saved line-number setting is invalid.",
        "autosave_error": "The saved auto-save setting is invalid.",
        "encoding_error": "The saved encoding is not supported.",
        "short_labels_error": "The saved short-label setting is invalid.",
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
        "settings_warning_title": "Editor settings",
    },
    "cs": {
        "window_title": "NotepadX",
        "tagline": "JEDNODUŠE. PŘEHLEDNĚ. PO SVÉM.",
        "file_menu": "Soubor",
        "settings_menu": "Nastavení",
        "view_menu": "Zobrazit",
        "editor_settings": "Nastavení editoru",
        "zoom_in": "Přiblížit",
        "zoom_out": "Oddálit",
        "zoom_reset": "Obnovit přiblížení",
        "zoom_status": "Velikost písma: {size} bodů",
        "toggle_line_numbers": "Přepnout čísla řádků",
        "toggle_word_wrap": "Přepnout zalamování",
        "new_file": "Nový soubor",
        "open_file": "Otevřít soubor…",
        "save": "Uložit",
        "save_as": "Uložit jako…",
        "close_tab": "Zavřít kartu",
        "exit": "Ukončit",
        "new_button": "＋  Nový",
        "open_button": "Otevřít",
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
        "line_numbers": "Zobrazovat čísla řádků",
        "autosave": "Automaticky ukládat každou minutu",
        "autosave_note": "Automatické ukládání funguje u pojmenovaných souborů.",
        "short_labels": "Zkrátit popisky statistik (Ř., SL., POZ.)",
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
        "language_error": "Uložený jazyk rozhraní není podporovaný.",
        "font_family_error": "Uložený typ písma není podporovaný.",
        "tab_width_error": "Uložená šířka tabulátoru není platná.",
        "line_numbers_error": "Uložená volba čísel řádků není platná.",
        "autosave_error": "Uložená volba automatického ukládání není platná.",
        "encoding_error": "Uložené kódování není podporované.",
        "short_labels_error": "Uložené zkrácené popisky nejsou platné.",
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
        self.plugin_manager_panel = None
        self.plugin_manager_window = None
        self.plugin_manager_tree = None
        self.plugin_manager_mode = None
        self.tabs = {}
        self.pending_file_paths = []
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
        self.short_labels = True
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
        file_menu.add_separator()
        file_menu.add_command(label=self._t("save"), accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label=self._t("save_as"), accelerator="Ctrl+Shift+S", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label=self._t("close_tab"), accelerator="Ctrl+W", command=self.close_current_tab)
        file_menu.add_command(label=self._t("exit"), command=self.close_application)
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
        menu.add_cascade(label=self._t("settings_menu"), menu=settings_menu)
        menu.add_cascade(label=self._t("view_menu"), menu=view_menu)
        menu.add_cascade(label=self._t("plugins_menu"), menu=plugins_menu)
        self.root.configure(menu=menu)
        self.menu = menu
        self.file_menu = file_menu
        self.settings_menu = settings_menu
        self.view_menu = view_menu
        self.plugins_menu = plugins_menu
        self.plugin_menu_dynamic_start = plugins_menu.index("end") + 1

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
        self.notebook = ttk.Notebook(self.workspace)
        self.workspace.add(self.notebook, weight=4)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.notebook.bind("<Button-1>", self._on_tab_click, add="+")

    def _on_tab_changed(self, _event=None):
        self._update_stats()
        self._update_page_controls()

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
        line_numbers = tk.BooleanVar(value=self.line_numbers)
        autosave = tk.BooleanVar(value=self.autosave)
        short_labels = tk.BooleanVar(value=self.short_labels)
        for label_key, variable in (
            ("word_wrap", wrap),
            ("line_numbers", line_numbers),
            ("autosave", autosave),
            ("short_labels", short_labels),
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
            self.line_numbers = line_numbers.get()
            self.autosave = autosave.get()
            self.short_labels = short_labels.get()
            self.encoding = encoding_options[encoding_value.get()]
            for tab in self.tabs.values():
                tab["editor"].configure(
                    font=(self.font_family, self.font_size),
                    wrap="word" if self.word_wrap else "none",
                    tabs=self._tab_stops(),
                )
                if self.word_wrap:
                    tab["horizontal"].grid_remove()
                else:
                    tab["horizontal"].grid()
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

    def _save_settings(self):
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
            "trusted_plugins": self.trusted_plugins,
        }
        try:
            os.makedirs(os.path.dirname(self.settings_path), exist_ok=True)
            with open(self.settings_path, "w", encoding="utf-8") as settings_file:
                json.dump(settings, settings_file, ensure_ascii=False, indent=2)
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
        self.menu.entryconfigure(0, label=self._t("file_menu"))
        self.menu.entryconfigure(1, label=self._t("settings_menu"))
        self.menu.entryconfigure(2, label=self._t("view_menu"))
        self.menu.entryconfigure(3, label=self._t("plugins_menu"))
        for index, key in (
            (0, "new_file"),
            (1, "open_file"),
            (3, "save"),
            (4, "save_as"),
            (6, "close_tab"),
            (7, "exit"),
        ):
            self.file_menu.entryconfigure(index, label=self._t(key))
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
        ):
            self.view_menu.entryconfigure(index, label=self._t(key))
        self.plugins_menu.entryconfigure(0, label=self._t("load_plugins"))
        self.plugins_menu.entryconfigure(1, label=self._t("open_plugins_folder"))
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
            if self.word_wrap:
                tab["horizontal"].grid_remove()
            else:
                tab["horizontal"].grid()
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
            "vertical": vertical,
            "encoding": self.encoding,
        }
        tab["gutter_font"] = tkfont.Font(root=self.root, font=editor.cget("font"))
        self.tabs[str(frame)] = tab
        self.notebook.add(frame, text=self._tab_title(tab))
        self.notebook.select(frame)
        vertical.configure(command=lambda *args, current=tab: self._scroll_page_window(current, *args))
        editor.configure(
            yscrollcommand=lambda first, last, current=tab: self._on_editor_scroll(
                current, first, last
            )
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
        self._set_status(self._t("new_status"))

    def open_file(self):
        paths = filedialog.askopenfilenames(
            title=self._t("open_dialog_title"),
            initialdir=self.folder,
            filetypes=[
                (
                    self._t("text_files"),
                    "*.txt *.py *.md *.json *.html *.css *.js *.java *.kt *.rs *.sh *.xml *.csv",
                ),
                (self._t("all_files"), "*.*"),
            ],
        )
        for path in paths:
            self._load_file(path)

    def _load_file(self, path):
        self.pending_file_paths.append(path)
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

    def _finish_open_file(self, path, result):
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
        if result.document:
            tab["page_max_columns"] = max(
                (len(line) for line in result.content.split("\n")),
                default=0,
            )
        self._refresh_tab_title(tab)
        self._update_stats()
        self._update_page_controls()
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
            tab["page_max_columns"] = max(
                (len(line) for line in content.split("\n")),
                default=0,
            )
            editor.mark_set("insert", "end-1c" if offset < 0 else "1.0")
            editor.see("insert")
            self._update_stats()
            self._update_page_controls()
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
            initialdir=os.path.dirname(tab["path"]) if tab["path"] else self.folder,
            initialfile=os.path.basename(tab["path"]) if tab["path"] else "",
            defaultextension=".txt",
            filetypes=[
                (self._t("text_file"), "*.txt"),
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
        self._set_status(self._t("saved_status", path=tab["path"]))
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
        if emit_change:
            self._emit_plugin_event("change", tab)

    def _refresh_page_max(self, tab):
        tab["stats_after_id"] = None
        if not any(current is tab for current in self.tabs.values()) or not tab["paged_document"]:
            return
        content = tab["editor"].get("1.0", "end-1c")
        tab["page_max_columns"] = max(
            (len(line) for line in content.split("\n")),
            default=0,
        )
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
        if tab["paged_document"]:
            tab["paged_document"].close()
        self.notebook.forget(tab["frame"])
        self.tabs.pop(str(tab["frame"]), None)
        if not self.tabs:
            self.new_file()
        else:
            self._update_stats()
            self._update_page_controls()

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
            content = editor.get("1.0", "end-1c")
            line_count = int(editor.index("end-1c").split(".")[0])
            longest_line = max((len(line) for line in content.split("\n")), default=0)
        self.position_label.configure(
            text=self._t("line_position", line=row, column=column + 1)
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
