# NotepadX installation

NotepadX is a native Tkinter desktop application. It requires Python 3.10 or
newer with Tkinter available. Tkinter is part of many Python distributions; if
it is missing, install Python with Tcl/Tk support and run the installer again.

From this folder, run:

```text
python install.py
```

The installer checks the required Python and Tkinter setup. It asks before
installing optional packages from `requirements.txt` (currently used for Lua
plugins), and separately asks before building the optional Rust scanner and
text-statistics library. If either optional feature is skipped or unavailable,
the editor continues with Python plugins and Python fallbacks for large-file
scanning and text statistics.

From the NotepadX folder (the parent of `Source`), start the editor with
dependency prompts and update information:

```text
python launcher.py
```

By default, press Enter to open the editor, or type `s` to open launcher
settings. Enable **Open the full launcher window at startup** there to switch
to the optional GUI on the next run. Launcher-specific options are saved in
`launcher-settings.json`, separate from editor settings. In GUI mode the
terminal minimizes immediately when the launcher window opens if that option
is enabled; turn it off in launcher settings to keep the terminal visible.
The launcher checks GitHub Releases but does not download or install updates
automatically.

To pin a specific Python interpreter, set the `python` field in
`launcher-settings.json` to its executable path, or select it in launcher
settings. The launcher validates that it can
import Tkinter and then starts NotepadX with that interpreter. On Windows,
leave the field empty or omit it to use the newest installed Python with
Tkinter. On other systems, the current Python is used by default.
Accepting an alternate interpreter in the launcher saves its path here; clear
the field to return to automatic selection.

On Windows, if Lua support is missing in the active Python, the launcher can
use another installed Python that already has both Tkinter and Lupa. Otherwise,
it asks before trying to install Lupa from a compatible prebuilt wheel. It
never compiles Lupa from source. If no wheel is available for the active Python,
use an installed Python that already has Lupa. Tkinter is included with Python's
Tcl/Tk component and cannot be installed with pip.

## Editor basics

- Choose **File > Open Folder** to set the project shown in the left-hand
  explorer. Expand folders and double-click a file to open it. The selected
  project folder is saved in `settings.json`.
- **File > Open Recent** lists up to 12 recently opened or saved files.
- In **Settings**, choose whether the launcher terminal minimizes after the
  editor opens. This preference applies the next time NotepadX starts.
- In **Settings**, enable **Restore open files on startup** to reopen the saved
  files from the previous session. Turn it off to clear and disable restoration.
- Press **Ctrl+F** to find text or **Ctrl+H** to find and replace. Use Enter
  and Shift+Enter to move between matches; replacement supports the current
  match or all matches.
- For paged large files, search and replace operate on the currently open
  block, not the entire file.

The installer does not build an executable.
