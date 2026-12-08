import importlib.util
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, TclError


PLUGIN_EVENTS = frozenset({"open", "save", "change"})


@dataclass(frozen=True)
class PluginEvent:
    name: str
    path: str | None
    paged: bool


class PluginAPI:
    def __init__(self, editor, manager, plugin_name):
        self._editor = editor
        self._manager = manager
        self._plugin_name = plugin_name

    def register_command(self, name, callback):
        self._manager.register_command(self._plugin_name, name, callback)

    def on(self, event_name, callback):
        self._manager.register_hook(self._plugin_name, event_name, callback)

    def get_text(self, selection_only=False):
        tab = self._editor._current_tab()
        if not tab:
            return ""
        widget = tab["editor"]
        if selection_only:
            try:
                start, end = widget.index("sel.first"), widget.index("sel.last")
            except TclError:
                return ""
        else:
            start, end = "1.0", "end-1c"
        return widget.get(start, end)

    def replace_text(self, text, selection_only=False):
        self._editor._plugin_replace_text(str(text), selection_only)

    def insert_text(self, text):
        self._editor._plugin_insert_text(str(text))

    def get_file_path(self):
        tab = self._editor._current_tab()
        return tab["path"] if tab else None

    def set_status(self, text):
        self._editor._set_status(str(text))


class PluginManager:
    def __init__(self, editor, directory, menu, dynamic_start):
        self.editor = editor
        self.directory = Path(directory)
        self.menu = menu
        self.dynamic_start = dynamic_start
        self.commands = []
        self.hooks = {event: [] for event in PLUGIN_EVENTS}
        self.modules = []
        self.lua_runtimes = []

    def available_plugins(self):
        if not self.directory.is_dir():
            return []
        return sorted(
            path
            for path in self.directory.iterdir()
            if path.is_file()
            and path.suffix.casefold() in (".py", ".lua")
            and not path.name.startswith("_")
        )

    def load_all(self):
        self.clear()
        errors = []
        loaded = 0
        for path in self.available_plugins():
            plugin_name = f"{path.stem} ({path.suffix[1:].upper()})"
            try:
                self._load_plugin(path, plugin_name)
            except Exception as error:
                self._remove_plugin(plugin_name)
                errors.append((path.name, error))
            else:
                loaded += 1
        self._rebuild_menu()
        return loaded, errors

    def clear(self):
        self.commands.clear()
        for callbacks in self.hooks.values():
            callbacks.clear()
        for module_name in self.modules:
            sys.modules.pop(module_name, None)
        self.modules.clear()
        self.lua_runtimes.clear()
        self._rebuild_menu()

    def register_command(self, plugin_name, name, callback):
        label = str(name).strip()
        if not label:
            raise ValueError("Plugin command names cannot be empty.")
        if not callable(callback):
            raise TypeError("Plugin command callback must be callable.")
        self.commands.append((plugin_name, f"{plugin_name}: {label}", callback))
        self._rebuild_menu()

    def register_hook(self, plugin_name, event_name, callback):
        event_name = str(event_name).casefold()
        if event_name not in PLUGIN_EVENTS:
            raise ValueError(
                f"Unsupported plugin event {event_name!r}; "
                f"choose from {', '.join(sorted(PLUGIN_EVENTS))}."
            )
        if not callable(callback):
            raise TypeError("Plugin event callback must be callable.")
        self.hooks[event_name].append((plugin_name, callback))

    def emit(self, event_name, tab):
        event = PluginEvent(
            name=event_name,
            path=tab["path"],
            paged=tab["paged_document"] is not None,
        )
        callbacks = self.hooks[event_name]
        for registration in tuple(callbacks):
            plugin_name, callback = registration
            try:
                callback(event)
            except Exception as error:
                callbacks.remove(registration)
                self._show_plugin_error(plugin_name, error)

    def _load_plugin(self, path, plugin_name):
        api = PluginAPI(self.editor, self, plugin_name)
        if path.suffix.casefold() == ".py":
            module_name = f"editor_plugin_{uuid.uuid4().hex}"
            spec = importlib.util.spec_from_file_location(module_name, path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Could not load plugin module: {path}")
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            try:
                spec.loader.exec_module(module)
                register = getattr(module, "register", None)
                if not callable(register):
                    raise ValueError("Python plugins must define register(api).")
                register(api)
            except Exception:
                sys.modules.pop(module_name, None)
                raise
            self.modules.append(module_name)
            return

        try:
            from lupa import LuaRuntime
        except ImportError as error:
            raise RuntimeError(self.editor._t("lua_runtime_missing")) from error

        runtime = LuaRuntime(
            unpack_returned_tuples=True,
            register_eval=False,
            register_builtins=False,
        )
        runtime.execute(path.read_text(encoding="utf-8"))
        register = runtime.globals().register
        if register is None:
            raise ValueError("Lua plugins must define register(api).")
        register(api)
        self.lua_runtimes.append(runtime)

    def _remove_plugin(self, plugin_name):
        self.commands = [
            item for item in self.commands if item[0] != plugin_name
        ]
        for event_name in self.hooks:
            self.hooks[event_name] = [
                item for item in self.hooks[event_name] if item[0] != plugin_name
            ]
        self._rebuild_menu()

    def _rebuild_menu(self):
        end = self.menu.index("end")
        if end is not None and end >= self.dynamic_start:
            self.menu.delete(self.dynamic_start, "end")
        for plugin_name, label, callback in self.commands:
            self.menu.add_command(
                label=label,
                command=lambda name=plugin_name, action=callback: self._run_command(
                    name,
                    action,
                ),
            )

    def _run_command(self, plugin_name, callback):
        try:
            callback()
        except Exception as error:
            self._show_plugin_error(plugin_name, error)

    def _show_plugin_error(self, plugin_name, error):
        messagebox.showerror(
            self.editor._t("plugin_error_title"),
            self.editor._t(
                "plugin_error_message",
                plugin=plugin_name,
                error=error,
            ),
            parent=self.editor.root,
        )
