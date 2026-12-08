import json
import os
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from text_editor import TextEditor


class EditorPolishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            root = tk.Tk()
            root.destroy()
        except tk.TclError as error:
            raise unittest.SkipTest(f"Tk is unavailable: {error}")

    def setUp(self):
        self.project_directory = tempfile.TemporaryDirectory()
        self.settings_directory = tempfile.TemporaryDirectory()
        self.settings_path = os.path.join(
            self.settings_directory.name,
            "settings.json",
        )
        with open(self.settings_path, "w", encoding="utf-8") as settings_file:
            json.dump({}, settings_file)

        self.root = tk.Tk()
        self.root.withdraw()
        with (
            patch.object(
                TextEditor,
                "_settings_path",
                lambda _editor: self.settings_path,
            ),
            patch.object(TextEditor, "_load_plugins_on_startup", lambda _editor: None),
        ):
            self.app = TextEditor(self.root)
        self.root.update()

    def tearDown(self):
        if self.app.search_panel.winfo_manager():
            self.app._hide_search_panel()
        self.root.destroy()
        self.project_directory.cleanup()
        self.settings_directory.cleanup()

    def test_find_replace_respects_case_and_replaces_all(self):
        editor = self.app._current_tab()["editor"]
        self.assertTrue(editor.bind("<Control-f>"))
        self.assertTrue(editor.bind("<Control-h>"))
        editor.insert("1.0", "Cat cat\ndog CAT catfish")
        self.app.search_query.set("cat")
        self.app._show_search_panel()
        self.root.update()

        self.assertEqual(len(self.app._find_matches(editor, "cat")), 4)
        self.app.match_case.set(True)
        self.app._on_search_options_changed()
        self.assertEqual(len(self.app._find_matches(editor, "cat")), 2)

        self.app.match_case.set(False)
        self.app.replace_value.set("fox")
        self.app._move_search_match(1)
        self.app._replace_search_match()
        self.app._replace_all_search_matches()
        self.assertEqual(
            editor.get("1.0", "end-1c"),
            "fox fox\ndog fox foxfish",
        )

    def test_short_status_labels_use_compact_cursor_position(self):
        editor = self.app._current_tab()["editor"]
        editor.insert("1.0", "first\nsecond")
        self.root.update()
        editor.mark_set("insert", "2.3")
        self.app.short_labels = True
        with patch(
            "text_editor.measure_text_stats",
            side_effect=AssertionError("Cursor movement should reuse text statistics."),
        ):
            self.app._update_stats()
        self.assertEqual(self.app.position_label.cget("text"), "2:4")

        self.app.short_labels = False
        self.app.language = "en"
        self.app._update_localized_widgets()
        self.assertEqual(
            self.app.position_label.cget("text"),
            "Line 2 · Column 4",
        )

        self.app.language = "cs"
        self.app._update_localized_widgets()
        self.assertEqual(
            self.app.position_label.cget("text"),
            "Řádek 2 · Sloupec 4",
        )

    def test_terminal_minimize_preference_is_saved(self):
        self.app.minimize_terminal_after_start = False
        self.assertTrue(self.app._save_settings())
        with open(self.settings_path, "r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
        self.assertFalse(settings["minimize_terminal_after_start"])

    def test_markdown_preview_is_embedded_and_updates_with_the_active_file(self):
        markdown_tab = self.app._current_tab()
        markdown_path = os.path.join(self.project_directory.name, "readme.markdown")
        markdown_tab["editor"].insert(
            "1.0",
            "# Preview\n\nThis is **bold** and `code`.",
        )
        self.app.markdown_preview_var.set(True)
        self.app._update_markdown_preview()
        self.root.update()
        self.assertIsNone(self.app.markdown_preview_frame)

        self.assertTrue(self.app._write_file(markdown_tab, markdown_path))
        self.root.update()

        preview = self.app.markdown_preview_text
        self.assertIn(str(self.app.markdown_preview_frame), self.app.editor_stack.panes())
        self.assertIn("Preview", preview.get("1.0", "end-1c"))
        self.assertIn("bold", preview.get("1.0", "end-1c"))
        self.assertNotIn("# Preview", preview.get("1.0", "end-1c"))
        self.assertTrue(preview.tag_ranges("h1"))
        self.assertTrue(preview.tag_ranges("bold"))
        self.assertTrue(preview.tag_ranges("inline_code"))

        markdown_tab["editor"].insert("end", "\n\nLive update")
        self.root.update()
        self.root.after(250, self.root.quit)
        self.root.mainloop()
        self.assertIn("Live update", preview.get("1.0", "end-1c"))

        self.app.new_file()
        self.root.update()
        self.assertNotIn(str(self.app.markdown_preview_frame), self.app.editor_stack.panes())
        self.app.notebook.select(markdown_tab["frame"])
        self.root.update()
        self.assertIn(str(self.app.markdown_preview_frame), self.app.editor_stack.panes())

        self.app.markdown_preview_var.set(False)
        self.app._update_markdown_preview()
        self.assertNotIn(str(self.app.markdown_preview_frame), self.app.editor_stack.panes())

    def test_scrollbars_follow_resize_and_preference(self):
        self.root.deiconify()
        self.root.minsize(100, 100)
        self.root.geometry("450x180")
        self.root.update()
        tab = self.app._current_tab()
        editor = tab["editor"]
        editor.insert("1.0", "\n".join(f"line {index}" for index in range(20)))
        self.root.update()
        self.assertEqual(tab["vertical"].winfo_manager(), "grid")

        self.root.geometry("900x700")
        self.root.update()
        self.assertGreaterEqual(editor.yview()[1], 0.999)
        self.assertEqual(tab["vertical"].winfo_manager(), "")

        self.root.geometry("450x300")
        editor.delete("1.0", "end")
        editor.insert("1.0", "x" * 70)
        self.root.update()
        self.assertEqual(tab["horizontal"].winfo_manager(), "grid")
        self.root.geometry("1100x700")
        self.root.update()
        self.assertGreaterEqual(editor.xview()[1], 0.999)
        self.assertEqual(tab["horizontal"].winfo_manager(), "")

        editor.delete("1.0", "end")
        editor.insert("1.0", "short")
        self.app.auto_hide_scrollbars = False
        self.app._schedule_scrollbar_update(tab)
        self.root.update()
        self.assertEqual(tab["vertical"].winfo_manager(), "grid")
        self.assertEqual(tab["horizontal"].winfo_manager(), "grid")

    def test_project_tree_loads_folders_and_saves_recent_files(self):
        project = self.project_directory.name
        nested_directory = os.path.join(project, "Folder")
        os.makedirs(nested_directory)
        nested_path = os.path.join(nested_directory, "nested.txt")
        project_file = os.path.join(project, "alpha.txt")
        with open(nested_path, "w", encoding="utf-8") as file:
            file.write("nested")
        with open(project_file, "w", encoding="utf-8") as file:
            file.write("project")
        os.makedirs(os.path.join(project, ".git"))

        self.app.project_folder = project
        self.app._refresh_project_tree()
        self.app._toggle_project_explorer()
        self.assertNotIn(str(self.app.project_panel), self.app.workspace.panes())
        self.app._toggle_project_explorer()
        self.assertEqual(self.app.workspace.panes()[0], str(self.app.project_panel))
        self.app.language = "cs"
        self.app._update_localized_widgets()
        self.assertEqual(self.app.project_title_label.cget("text"), "PROJEKT")
        self.assertEqual(self.app.menu.entrycget(1, "label"), "Úpravy")
        root_item = self.app.project_root_item
        children = self.app.project_tree.get_children(root_item)
        self.assertEqual(
            [self.app.project_tree.item(item, "text") for item in children],
            ["Folder", "alpha.txt"],
        )

        self.app.project_tree.focus(children[0])
        self.app._on_project_tree_open()
        nested_item = self.app.project_tree.get_children(children[0])[0]
        self.assertEqual(self.app.project_tree.item(nested_item, "text"), "nested.txt")

        opened_paths = []
        self.app._load_file = opened_paths.append
        self.app.project_tree.focus(children[1])
        self.app._on_project_tree_activate()
        self.assertEqual(opened_paths, [project_file])

        self.app._record_recent_file(project_file)
        self.assertEqual(self.app.recent_menu.index("end"), 0)
        self.app.project_folder = self.project_directory.name
        self.app._load_settings()
        self.assertEqual(self.app.recent_files, [project_file])
        self.assertEqual(self.app.project_folder, project)

    def test_python_and_lua_examples_create_embedded_plugin_panels(self):
        examples_directory = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "Examples",
            "Plugins",
        )
        self.app.plugin_manager.directory = Path(examples_directory)

        with patch("plugin_manager.messagebox.showerror") as showerror:
            loaded, errors = self.app.plugin_manager.load_all()
            self.assertGreaterEqual(loaded, 2)
            self.assertFalse(errors)

            panel_commands = [
                (plugin_name, callback)
                for plugin_name, _label, callback in self.app.plugin_manager.commands
                if plugin_name.casefold().startswith("editor_panel_example")
            ]
            self.assertEqual(
                {plugin_name for plugin_name, _callback in panel_commands},
                {"editor_panel_example (LUA)", "editor_panel_example (PY)"},
            )
            for plugin_name, callback in panel_commands:
                self.app.plugin_manager._run_command(plugin_name, callback)
                self.assertFalse(showerror.called, showerror.call_args_list)
                panel = self.app.plugin_panels[plugin_name]
                self.assertEqual(
                    panel._container.winfo_toplevel(),
                    self.root,
                )
                children = panel._content.winfo_children()
                self.assertEqual(
                    [widget.winfo_class() for widget in children],
                    ["TLabel", "TEntry", "TButton"],
                    plugin_name,
                )
                entry, button = children[1:]
                entry.delete(0, "end")
                entry.insert(0, plugin_name)
                button.invoke()
                self.root.update()
                self.assertFalse(showerror.called, showerror.call_args_list)
                self.assertEqual(self.app.status_label.cget("text"), plugin_name)

                panel.close()
                self.assertFalse(panel.exists())
                self.app.plugin_manager._run_command(plugin_name, callback)
                self.assertIsNot(self.app.plugin_panels[plugin_name], panel)

            self.assertFalse(showerror.called)
            self.app.plugin_manager.clear()
            self.assertFalse(self.app.plugin_panels)


if __name__ == "__main__":
    unittest.main()
