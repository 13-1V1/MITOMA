// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Linq;
using Godot;

/// <summary>
///   Gives players who saved their controls before MITOMA's controller map existed the new controller buttons.
///   Thrive's saved controls fully replace an action's bindings, so without this an old settings file hides every
///   pad button MITOMA added to project.godot.
/// </summary>
/// <remarks>
///   <para>
///     Runs once per <see cref="VERSION"/>: for each action MITOMA gave a controller button, any default controller
///     binding missing from the saved controls is added. Keyboard and mouse bindings and all other actions are never
///     touched. A player who later removes a pad binding on purpose keeps it removed, because this doesn't run again.
///   </para>
/// </remarks>
public static class MitomaPadDefaults
{
    /// <summary>
    ///   Bump when tools/mitoma/apply_pad_bindings.py adds bindings that old saves should also get.
    /// </summary>
    private const int VERSION = 1;

    /// <summary>
    ///   The actions tools/mitoma/apply_pad_bindings.py adds controller buttons to. Keep the two in step.
    /// </summary>
    private static readonly string[] MitomaActions =
    {
        "g_toggle_engulf", "g_sprint", "g_secrete_slime", "g_eject_engulfed", "g_reproduce", "g_toggle_binding",
        "g_zoom_in", "g_zoom_out", "g_toggle_mucocyst", "g_fire_siderophore", "ui_cancel", "g_pause",
        "e_pan_left", "e_pan_right", "e_pan_up", "e_pan_down", "e_delete", "e_undo", "e_redo", "e_reset_camera",
    };

    public static void Apply()
    {
        var mitoma = MitomaSettings.Instance;
        if (mitoma.PadDefaultsVersion >= VERSION)
            return;

        var settings = Settings.Instance;
        var saved = settings.CurrentControls.Value;
        var defaults = Settings.GetDefaultControls();

        int added = 0;
        foreach (var action in MitomaActions)
        {
            if (!defaults.Data.TryGetValue(action, out var defaultKeys) ||
                !saved.Data.TryGetValue(action, out var savedKeys))
            {
                continue;
            }

            foreach (var key in defaultKeys.Where(IsPad))
            {
                if (savedKeys.Contains(key))
                    continue;

                savedKeys.Add((SpecifiedInputKey)key.Clone());
                ++added;
            }
        }

        if (added > 0)
        {
            settings.ApplyInputSettings();
            if (!settings.Save())
                GD.PrintErr("MITOMA: could not save controls after adding controller defaults");

            GD.Print("MITOMA: added ", added, " controller bindings to saved controls");
        }

        MitomaSettings.Set(s => s.PadDefaultsVersion = VERSION);
    }

    private static bool IsPad(SpecifiedInputKey key)
    {
        return key.Type is SpecifiedInputKey.InputType.ControllerButton or SpecifiedInputKey.InputType.ControllerAxis;
    }
}
