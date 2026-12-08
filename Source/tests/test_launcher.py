import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


LAUNCHER_PATH = Path(__file__).resolve().parents[2] / "lounch.py"
LAUNCHER_SPEC = importlib.util.spec_from_file_location(
    "notepadx_launcher",
    LAUNCHER_PATH,
)
launcher = importlib.util.module_from_spec(LAUNCHER_SPEC)
LAUNCHER_SPEC.loader.exec_module(launcher)


class LauncherSettingsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.settings_path = Path(self.directory.name) / "settings.json"

    def tearDown(self):
        self.directory.cleanup()

    def test_terminal_minimize_defaults_to_enabled(self):
        self.assertEqual(
            launcher._read_minimize_terminal(self.settings_path),
            (True, None),
        )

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


if __name__ == "__main__":
    unittest.main()
