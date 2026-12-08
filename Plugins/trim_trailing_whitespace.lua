function register(api)
    local function trim_trailing_whitespace()
        local text = api.get_text()
        if text == "" then
            api.set_status("Current block is empty.")
            return
        end

        local has_final_newline = text:sub(-1) == "\n"
        local lines = {}
        for line in (text .. "\n"):gmatch("(.-)\n") do
            table.insert(lines, line)
        end
        if has_final_newline then
            table.remove(lines)
        end

        local changed = 0
        for index, line in ipairs(lines) do
            local trimmed = line:gsub("[ \t]+$", "")
            if trimmed ~= line then
                changed = changed + 1
                lines[index] = trimmed
            end
        end

        if changed > 0 then
            local updated = table.concat(lines, "\n")
            if has_final_newline then
                updated = updated .. "\n"
            end
            api.replace_text(updated)
        end
        api.set_status(
            string.format(
                "Trimmed trailing whitespace from %d line(s) in the current block.",
                changed
            )
        )
    end

    api.register_command(
        "Trim trailing whitespace in current block",
        trim_trailing_whitespace
    )
end
