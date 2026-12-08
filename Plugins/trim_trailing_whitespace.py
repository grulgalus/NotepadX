def register(api):
    def trim_trailing_whitespace():
        text = api.get_text()
        lines = text.splitlines(keepends=True)
        updated_lines = []
        changed_count = 0

        for line in lines:
            content = line.rstrip("\r\n")
            line_ending = line[len(content):]
            trimmed_content = content.rstrip(" \t")
            if trimmed_content != content:
                changed_count += 1
            updated_lines.append(trimmed_content + line_ending)

        if changed_count:
            api.replace_text("".join(updated_lines))
        api.set_status(
            f"Trimmed trailing whitespace from {changed_count} line(s) in the current block."
        )

    api.register_command(
        "Trim trailing whitespace in current block",
        trim_trailing_whitespace,
    )
