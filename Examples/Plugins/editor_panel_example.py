def register(api):
    panel = None

    def show_panel():
        nonlocal panel
        if panel is None or not panel.exists():
            panel = api.create_panel("Example plugin panel")
            panel.add_label("This panel is embedded inside the NotepadX editor.")
            entry = panel.add_entry("Type a message")
            panel.add_button(
                "Show message in status bar",
                lambda: api.set_status(entry.get()),
            )
        else:
            panel.show()

    api.register_command("Open embedded example panel", show_panel)
