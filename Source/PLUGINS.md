# NotepadX Plugins

## Plugin folders

NotepadX loads plugins from `Documents/NotepadX/Plugins`. Put your personal
`.py` and `.lua` plugins in that folder. Personal plugin files are intentionally
not tracked in Git.

The repository's example plugins are in `Examples/Plugins`. They are not loaded
automatically. Copy any example you want to use into your active `Plugins`
folder.

Each `.py` or `.lua` file must define `register(api)`. Plugins execute as regular
code with the current user's permissions; they are not sandboxed. The editor
asks for approval before running a new or changed plugin. Approval is tied to
the file's contents, so changing a plugin requires approval again.

## Included examples

The `Examples/Plugins` folder contains Python and Lua versions of these
commands:

- `uppercase_selection` and `lowercase_selection` convert the selection.
- `word_count` reports word and character counts for the current editor block.
- `sort_selected_lines` sorts the selected lines alphabetically.
- `trim_trailing_whitespace` removes trailing spaces and tabs from the current
  editor block.
- `editor_panel_example` adds a command that opens a panel inside the editor.

The text-processing commands work on the current block when a large file is
paged. Python plugins need no additional package. Lua plugins require Lupa.
The launcher can install Lupa from a compatible prebuilt wheel or use another
installed Python that already has Lupa and Tkinter.

## Python

```python
def register(api):
    def uppercase_selection():
        selected = api.get_text(selection_only=True)
        if selected:
            api.replace_text(selected.upper(), selection_only=True)

    api.register_command("Uppercase selection", uppercase_selection)
    api.on("save", lambda event: api.set_status(f"Saved: {event.path}"))
```

## Lua

Lua plugins require Lupa. Run the installer and approve the optional dependency,
or install it manually:

```text
python -m pip install -r requirements.txt
```

```lua
function register(api)
    api.register_command("Insert Lua text", function()
        api.insert_text("Hello from Lua!")
    end)

    api.on("save", function(event)
        api.set_status("Saved: " .. (event.path or "untitled"))
    end)
end
```

## API

- `api.register_command(name, callback)` adds a command to the Plugins menu.
- `api.on("open" | "save" | "change", callback)` registers an event handler.
  The callback receives `event.name`, `event.path`, and `event.paged`. The
  `save` event runs immediately before the file is written.
- `api.get_text(selection_only=False)` returns the selected text or the active
  editor/block contents.
- `api.replace_text(text, selection_only=False)` replaces the selection or the
  active editor/block contents.
- `api.insert_text(text)` inserts text at the cursor.
- `api.get_file_path()` returns the active file path, or `None`/`nil`.
- `api.set_status(text)` displays a message in the status bar.
- `api.create_panel(title)` opens a panel docked inside the editor.

Plugin panels provide `add_label(text)`, `add_button(text, callback)`,
`add_entry(initial_text="")`, and `add_text_area(text="", height=8,
read_only=True)`. Entry handles provide `get()` and `set(text)`. Panels also
provide `show()`, `close()`, `exists()`, and `set_title(title)`.

For paged large files, text APIs operate on the currently open block, not the
entire file.
