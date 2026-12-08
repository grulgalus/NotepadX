local lowercase_to_uppercase = {
    ["á"] = "Á", ["č"] = "Č", ["ď"] = "Ď", ["é"] = "É",
    ["ě"] = "Ě", ["í"] = "Í", ["ň"] = "Ň", ["ó"] = "Ó",
    ["ř"] = "Ř", ["š"] = "Š", ["ť"] = "Ť", ["ú"] = "Ú",
    ["ů"] = "Ů", ["ý"] = "Ý", ["ž"] = "Ž", ["ä"] = "Ä",
    ["ö"] = "Ö", ["ü"] = "Ü", ["ß"] = "SS",
}

local function uppercase(text)
    text = text:gsub("[a-z]", string.upper)
    for lowercase, uppercase_character in pairs(lowercase_to_uppercase) do
        text = text:gsub(lowercase, uppercase_character)
    end
    return text
end

function register(api)
    local function uppercase_selection()
        local selected = api.get_text(true)
        if not selected or selected == "" then
            api.set_status("Select text to convert to uppercase.")
            return
        end
        api.replace_text(uppercase(selected), true)
    end

    api.register_command("Convert selection to UPPERCASE", uppercase_selection)
end
