def register(api):
    def show_word_count():
        text = api.get_text()
        word_count = len(text.split())
        character_count = len(text)
        api.set_status(
            f"Current block: {word_count} words, {character_count} characters."
        )

    api.register_command("Count words and characters", show_word_count)
