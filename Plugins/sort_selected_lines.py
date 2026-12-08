def register(api):
    def sort_selected_lines():
        selected = api.get_text(selection_only=True)
        if not selected:
            api.set_status("Select lines to sort.")
            return

        lines = selected.split("\n")
        has_trailing_newline = len(lines) > 1 and lines[-1] == ""
        if has_trailing_newline:
            lines.pop()
        if len(lines) < 2:
            api.set_status("Select at least two lines to sort.")
            return

        sorted_lines = sorted(lines, key=str.casefold)
        result = "\n".join(sorted_lines)
        if has_trailing_newline:
            result += "\n"
        api.replace_text(result, selection_only=True)

    api.register_command("Sort selected lines (A-Z)", sort_selected_lines)
