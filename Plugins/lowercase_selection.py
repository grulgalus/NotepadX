def register(api):
    def lowercase_selection():
        selected = api.get_text(selection_only=True)
        if not selected:
            api.set_status("Select text to convert to lowercase.")
            return
        api.replace_text(selected.lower(), selection_only=True)

    api.register_command("Convert selection to lowercase", lowercase_selection)
