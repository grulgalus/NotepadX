local uppercase_to_lowercase = {
    ["Á"] = "á", ["Č"] = "č", ["Ď"] = "ď", ["É"] = "é",
    ["Ě"] = "ě", ["Í"] = "í", ["Ň"] = "ň", ["Ó"] = "ó",
    ["Ř"] = "ř", ["Š"] = "š", ["Ť"] = "ť", ["Ú"] = "ú",
    ["Ů"] = "ů", ["Ý"] = "ý", ["Ž"] = "ž", ["Ä"] = "ä",
    ["Ö"] = "ö", ["Ü"] = "ü",
}

local function lowercase(text)
    text = text:gsub("[A-Z]", string.lower)
    for uppercase_character, lowercase_character in pairs(uppercase_to_lowercase) do
        text = text:gsub(uppercase_character, lowercase_character)
    end
    return text
end

function register(api)
    local function lowercase_selection()
        local selected = api.get_text(true)
        if not selected or selected == "" then
            api.set_status("Select text to convert to lowercase.")
            return
        end
        api.replace_text(lowercase(selected), true)
    end

    api.register_command("Convert selection to lowercase", lowercase_selection)
end
