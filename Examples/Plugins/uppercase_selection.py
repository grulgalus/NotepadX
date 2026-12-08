def register(api):
    def uppercase_selection():
        selected = api.get_text(selection_only=True)
        if not selected:
            api.set_status("Select text to convert to uppercase.")
            return
        api.replace_text(selected.upper(), selection_only=True)

    api.register_command("Convert selection to UPPERCASE", uppercase_selection)
