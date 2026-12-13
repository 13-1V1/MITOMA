// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System;
using Godot;

/// <summary>
///   Adds MITOMA's look toggles (Options → Graphics) to Thrive's options menu at
///   runtime, styled like Thrive's own rows, so OptionsMenu.tscn stays untouched.
///   Changes save straight away to MitomaSettings (no Apply needed).
/// </summary>
public static class MitomaOptions
{
    private const string BLOCK_NAME = "MitomaLook";

    // Thrive's "background particles" toggle: our block goes right after its row.
    private const string ANCHOR_TOGGLE = "DisplayBackgroundParticles";

    public static void AddTo(Control optionsMenu)
    {
        var anchor = optionsMenu.FindChild(ANCHOR_TOGGLE, true, false) as Control;

        // Row = anchor's HBox parent's VBox; the list is the row's parent.
        var row = anchor?.GetParent()?.GetParent() as Control;
        var list = row?.GetParent();
        if (row == null || list == null)
        {
            GD.PrintErr("MITOMA: options anchor not found, look toggles not added");
            return;
        }

        if (list.HasNode(BLOCK_NAME))
            return;

        var block = new VBoxContainer { Name = BLOCK_NAME, SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        block.AddChild(new HSeparator());
        block.AddChild(new Label { Text = "MITOMA look" });

        var s = MitomaSettings.Instance;
        AddToggle(block, "Color grading (per-biome water color)", s.ColorGrade, v => s.ColorGrade = v);
        AddToggle(block, "Vignette (dark screen edges)", s.Vignette, v => s.Vignette = v);
        AddToggle(block, "Film grain", s.FilmGrain, v => s.FilmGrain = v);
        AddToggle(block, "Caustic light", s.Caustics, v => s.Caustics = v);
        AddToggle(block, "Gore (bloody death bursts)", s.Gore, v => s.Gore = v);

        list.AddChild(block);
        list.MoveChild(block, row.GetIndex() + 1);
    }

    private static void AddToggle(Container block, string text, bool value, Action<bool> setter)
    {
        var hbox = new HBoxContainer();
        hbox.AddChild(new Label
        {
            Text = text,
            CustomMinimumSize = new Vector2(250, 0),
            SizeFlagsHorizontal = Control.SizeFlags.ExpandFill,
            AutowrapMode = TextServer.AutowrapMode.WordSmart,
        });

        var toggle = new CheckButton { ButtonPressed = value };
        toggle.Toggled += pressed => MitomaSettings.Set(_ => setter(pressed));
        hbox.AddChild(toggle);
        block.AddChild(hbox);
    }
}
