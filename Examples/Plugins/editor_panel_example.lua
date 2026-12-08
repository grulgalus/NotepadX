function register(api)
    local panel = nil

    local function show_panel()
        if panel == nil or not panel.exists() then
            panel = api.create_panel("Example plugin panel")
            panel.add_label("This panel is embedded inside the NotepadX editor.")
            local entry = panel.add_entry("Type a message")
            panel.add_button(
                "Show message in status bar",
                function()
                    api.set_status(entry.get())
                end
            )
        else
            panel.show()
        end
    end

    api.register_command("Open embedded example panel", show_panel)
end
