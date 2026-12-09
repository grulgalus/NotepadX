import importlib.util
import json
import os
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


LAUNCHER_PATH = Path(__file__).resolve().parents[2] / "launcher.py"
LAUNCHER_SPEC = importlib.util.spec_from_file_location(
    "notepadx_launcher",
    LAUNCHER_PATH,
)
launcher = importlib.util.module_from_spec(LAUNCHER_SPEC)
LAUNCHER_SPEC.loader.exec_module(launcher)


class LauncherSettingsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.settings_path = Path(self.directory.name) / "launcher-settings.json"

    def tearDown(self):
        self.directory.cleanup()

    def test_terminal_minimize_defaults_to_enabled(self):
        self.assertEqual(
            launcher._read_minimize_terminal(self.settings_path),
            (True, None),
        )

    def test_full_launcher_gui_defaults_to_disabled(self):
        self.assertEqual(
            launcher._read_launcher_gui_enabled(self.settings_path),
            (False, None),
        )

    def test_main_opens_launcher_window_when_gui_is_enabled(self):
        self.settings_path.write_text(
            json.dumps(
                {
                    "launcher_gui_enabled": True,
                    "minimize_terminal_after_start": False,
                }
            ),
            encoding="utf-8",
        )
        with (
            patch.object(launcher, "_settings_path", return_value=self.settings_path),
            patch.object(launcher, "ENTRY_POINT", self.settings_path),
            patch.object(launcher, "_find_latest_python_with_tkinter", return_value=None),
            patch.object(launcher, "_available_plugins", return_value=[]),
            patch.object(launcher, "_current_tkinter_error", return_value=None),
            patch.object(launcher, "_current_python_has_lua", return_value=True),
            patch.object(launcher, "_print_startup_info"),
            patch.object(launcher, "_check_updates"),
            patch.object(
                launcher,
                "_show_launcher_home",
                return_value={"action": "exit", "python": None},
            ) as show_home,
            patch.object(launcher, "_launch_prompt") as launch_prompt,
        ):
            result = launcher.main()

        self.assertEqual(result, 0)
        show_home.assert_called_once_with(self.settings_path, False)
        launch_prompt.assert_not_called()

    def test_terminal_minimize_reads_saved_value(self):
        self.settings_path.write_text(
            json.dumps({"minimize_terminal_after_start": False}),
            encoding="utf-8",
        )
        self.assertEqual(
            launcher._read_minimize_terminal(self.settings_path),
            (False, None),
        )

    def test_invalid_terminal_minimize_setting_warns_and_defaults_enabled(self):
        self.settings_path.write_text(
            json.dumps({"minimize_terminal_after_start": "yes"}),
            encoding="utf-8",
        )
        enabled, error = launcher._read_minimize_terminal(self.settings_path)
        self.assertTrue(enabled)
        self.assertIsNotNone(error)

    def test_minimize_console_uses_windows_minimize_command(self):
        kernel32 = Mock()
        kernel32.GetConsoleWindow.return_value = 123
        user32 = Mock()
        windll = SimpleNamespace(kernel32=kernel32, user32=user32)
        with patch.object(launcher.os, "name", "nt"), patch.object(
            launcher.ctypes,
            "windll",
            windll,
            create=True,
        ):
            launcher._minimize_console("en")
        user32.ShowWindow.assert_called_once_with(123, 6)

    def test_taskbar_app_id_is_set_for_notepadx(self):
        shell32 = Mock()
        shell32.SetCurrentProcessExplicitAppUserModelID.return_value = 0
        windll = SimpleNamespace(shell32=shell32)
        with patch.object(launcher.os, "name", "nt"), patch.object(
            launcher.ctypes,
            "windll",
            windll,
            create=True,
        ):
            launcher._set_taskbar_app_id("en")
        shell32.SetCurrentProcessExplicitAppUserModelID.assert_called_once_with(
            "grulgalus.NotepadX"
        )

    def test_launcher_settings_save_writes_launcher_preferences(self):
        self.settings_path.write_text(
            json.dumps({"future_launcher_option": "keep"}),
            encoding="utf-8",
        )
        error = launcher._save_launcher_settings(
            self.settings_path,
            "cs",
            "",
            False,
            True,
        )

        self.assertIsNone(error)
        settings = json.loads(self.settings_path.read_text(encoding="utf-8"))
        self.assertEqual(settings["future_launcher_option"], "keep")
        self.assertEqual(settings["language"], "cs")
        self.assertEqual(settings["python"], "")
        self.assertFalse(settings["minimize_terminal_after_start"])
        self.assertTrue(settings["launcher_gui_enabled"])

    def test_startup_prompt_opens_settings_on_s_and_restarts_for_python_change(self):
        selected_python = Path(self.directory.name) / "python.exe"
        with patch.object(
            launcher,
            "_show_launcher_settings",
            return_value={"language": "cs", "python": str(selected_python)},
        ) as show_settings, patch("builtins.input", return_value="s"):
            decision, python_path = launcher._launch_prompt(
                "en",
                self.settings_path,
            )

        show_settings.assert_called_once_with(self.settings_path)
        self.assertEqual(decision, "restart")
        self.assertEqual(python_path, selected_python)

    def test_launcher_settings_gui_saves_values(self):
        try:
            root = tk.Tk()
            root.destroy()
        except tk.TclError as error:
            self.skipTest(f"Tk is unavailable: {error}")

        def click_save(dialog):
            widgets = list(dialog.winfo_children())
            save_buttons = []
            while widgets:
                widget = widgets.pop()
                widgets.extend(widget.winfo_children())
                if (
                    widget.winfo_class() == "Button"
                    and widget.cget("text") == "Save"
                ):
                    save_buttons.append(widget)
            save_button = save_buttons[0]
            self.assertEqual(save_button.cget("foreground"), "#ffffff")
            self.assertEqual(save_button.cget("background"), "#4f6df5")
            dimensions = dialog.geometry().split("+", 1)[0].split("x")
            self.assertGreaterEqual(int(dimensions[0]), 720)
            self.assertGreaterEqual(int(dimensions[1]), 400)
            save_button.invoke()

        icon_paths = []
        default_icon_paths = []
        original_iconbitmap = tk.Tk.iconbitmap

        def capture_icon(dialog, *args, **kwargs):
            if args:
                icon_paths.extend(args)
            if "default" in kwargs:
                default_icon_paths.append(kwargs["default"])
            return original_iconbitmap(dialog, *args, **kwargs)

        with (
            patch.object(launcher, "_set_taskbar_app_id") as set_taskbar_id,
            patch.object(tk.Tk, "iconbitmap", capture_icon),
            patch.object(tk.Tk, "mainloop", click_save),
        ):
            result = launcher._show_launcher_settings(self.settings_path)

        self.assertEqual(
            result,
            {
                "language": "en",
                "python": "",
                "gui_enabled": False,
                "minimize_terminal": True,
            },
        )
        set_taskbar_id.assert_called_once_with("en")
        if os.name == "nt":
            self.assertEqual(
                icon_paths,
                [str(launcher.SOURCE_DIR / "text_editor.ico")],
            )
            self.assertEqual(
                default_icon_paths,
                [str(launcher.SOURCE_DIR / "text_editor.ico")],
            )
        settings = json.loads(self.settings_path.read_text(encoding="utf-8"))
        self.assertEqual(settings["language"], "en")
        self.assertEqual(settings["python"], "")
        self.assertTrue(settings["minimize_terminal_after_start"])
        self.assertFalse(settings["launcher_gui_enabled"])

    def test_launcher_home_schedules_terminal_minimize_and_launches(self):
        try:
            root = tk.Tk()
            root.destroy()
        except tk.TclError as error:
            self.skipTest(f"Tk is unavailable: {error}")

        scheduled_callbacks = []

        def capture_after(_dialog, milliseconds, callback=None, *args):
            self.assertEqual(milliseconds, 150)
            scheduled_callbacks.append((callback, args))

        def click_launch(dialog):
            self.assertEqual(len(scheduled_callbacks), 1)
            callback, args = scheduled_callbacks.pop()
            callback(*args)
            widgets = list(dialog.winfo_children())
            while widgets:
                widget = widgets.pop()
                widgets.extend(widget.winfo_children())
                if (
                    widget.winfo_class() == "Button"
                    and widget.cget("text") == "Launch NotepadX"
                ):
                    widget.invoke()
                    return
            self.fail("Launcher home did not create its Launch button.")

        with (
            patch.object(tk.Misc, "after", capture_after),
            patch.object(tk.Tk, "mainloop", click_launch),
            patch.object(launcher, "_minimize_console") as minimize_console,
        ):
            result = launcher._show_launcher_home(self.settings_path, True)

        self.assertEqual(result["action"], "launch")
        minimize_console.assert_called_once_with("en")


if __name__ == "__main__":
    unittest.main()
