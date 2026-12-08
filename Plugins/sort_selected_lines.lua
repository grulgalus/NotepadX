local uppercase_to_lowercase = {
    ["Á"] = "á", ["Č"] = "č", ["Ď"] = "ď", ["É"] = "é",
    ["Ě"] = "ě", ["Í"] = "í", ["Ň"] = "ň", ["Ó"] = "ó",
    ["Ř"] = "ř", ["Š"] = "š", ["Ť"] = "ť", ["Ú"] = "ú",
    ["Ů"] = "ů", ["Ý"] = "ý", ["Ž"] = "ž",
}

local function casefold(text)
    text = text:gsub("[A-Z]", string.lower)
    for uppercase_character, lowercase_character in pairs(uppercase_to_lowercase) do
        text = text:gsub(uppercase_character, lowercase_character)
    end
    return text
end

function register(api)
    local function sort_selected_lines()
        local selected = api.get_text(true)
        if not selected or selected == "" then
            api.set_status("Select lines to sort.")
            return
        end

        local has_final_newline = selected:sub(-1) == "\n"
        local lines = {}
        for line in (selected .. "\n"):gmatch("(.-)\n") do
            table.insert(lines, line)
        end
        if has_final_newline then
            table.remove(lines)
        end
        if #lines < 2 then
            api.set_status("Select at least two lines to sort.")
            return
        end

        table.sort(lines, function(left, right)
            return casefold(left) < casefold(right)
        end)
        local result = table.concat(lines, "\n")
        if has_final_newline then
            result = result .. "\n"
        end
        api.replace_text(result, true)
    end

    api.register_command("Sort selected lines (A-Z)", sort_selected_lines)
end
