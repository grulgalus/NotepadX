# NotepadX

NotepadX is a native desktop plain-text editor built with Python and Tkinter.
It is a desktop application, not a web app.

## Features

- Multiple open documents with configurable fonts, themes, tab width, and zoom.
- Line numbers, live line and column statistics, and cursor position.
- Project folder explorer and a menu of recently opened files.
- Find and replace, word wrapping, and configurable scrollbars.
- Native in-editor Markdown preview for `.md` and `.markdown` files (the
  currently loaded block for paged large files).
- Optional restoration of all open files on startup.
- Paged editing for large files and faster live text statistics with the
  optional Rust extension.
- Optional launcher-terminal minimization after opening the editor.
- Python plugins and optional Lua plugins, including panels embedded in the
  editor.

## Requirements

- Python 3.10 or newer with Tkinter available.
- Lupa is optional and required only for Lua plugins.
- The Rust scanner and text-statistics extension are optional; Python
  fallbacks are used when they are unavailable.

## Install

From the repository root, run the installer from `Source`:

```text
cd Source
python install.py
```

The installer asks before adding optional dependencies. The editor can still
run without Lua support or the Rust extension.

## Run

From the repository root:

```text
python launcher.py
```

By default, the launcher uses its console prompt: press Enter to open the
editor, or type `s` for settings. Enable **Open the full launcher window at
startup** there to use the optional GUI on the next launch. Launcher options
are saved separately in the ignored `launcher-settings.json` file. In GUI mode,
the terminal minimizes as soon as the window opens; this can be disabled in
launcher settings or the editor's Settings. The launcher checks GitHub for
updates but does not download them automatically.

## Plugins

Personal plugins go in the active `Plugins` folder. Example Python and Lua
plugins are in [`Examples/Plugins`](Examples/Plugins); copy any example you
want to use into the active plugin folder. Plugins run with the current user's
permissions and are not sandboxed. The editor asks for approval before loading
a new or changed plugin.

See [plugin documentation](Source/PLUGINS.md) for the plugin API and
[installation notes](Source/INSTALL.md) for interpreter selection and setup.
