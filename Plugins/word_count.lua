function register(api)
    local function show_word_count()
        local text = api.get_text()
        local words = 0
        for _ in text:gmatch("%S+") do
            words = words + 1
        end

        local characters = #text
        if utf8 and utf8.len then
            characters = utf8.len(text) or characters
        end
        api.set_status(
            string.format(
                "Current block: %d words, %d characters.",
                words,
                characters
            )
        )
    end

    api.register_command("Count words and characters", show_word_count)
end
