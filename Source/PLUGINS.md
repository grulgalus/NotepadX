# NotepadX plugins

Plugins are loaded from:

`Documents/NotepadX/Plugins`

Each `.py` or `.lua` file must define `register(api)`. Plugins execute as regular
code with the current user's permissions; they are not sandboxed. The editor
asks for approval before running a new or changed plugin. Approval is tied to
the file's contents, so changing a plugin requires approval again.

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

Python plugins need no additional package.

## Included example plugins

The default `Plugins` folder includes these Python commands:

- `uppercase_selection.py` and `lowercase_selection.py` convert the selection.
- `word_count.py` reports word and character counts for the current editor block.
- `sort_selected_lines.py` sorts the selected lines alphabetically.
- `trim_trailing_whitespace.py` removes trailing spaces and tabs from the
  current editor block.

The text-processing commands work on the current block when a large file is
paged. The editor asks for approval before loading these new plugin files.

Matching Lua files (`uppercase_selection.lua`, `lowercase_selection.lua`,
`word_count.lua`, `sort_selected_lines.lua`, and
`trim_trailing_whitespace.lua`) are included beside the Python examples.
Lua requires the optional Lupa package. The launcher offers to install it, or
can switch to another installed Python that already has Lupa and Tkinter.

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

For paged large files, text APIs operate on the currently open block, not the
entire file.
