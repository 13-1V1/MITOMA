// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System;
using System.Text.Json;
using Godot;

/// <summary>
///   MITOMA's own player settings (look toggles). Kept in a separate file from
///   Thrive's settings so upstream setting changes never collide with ours.
/// </summary>
public class MitomaSettings
{
    private const string PATH = "user://mitoma_settings.json";

    private static MitomaSettings? instance;

    /// <summary>
    ///   Fired after any value is changed through <see cref="Set"/>.
    /// </summary>
    public static event Action? Changed;

    public static MitomaSettings Instance => instance ??= Load();

    public bool ColorGrade { get; set; } = true;
    public bool Vignette { get; set; } = true;
    public bool FilmGrain { get; set; } = true;
    public bool Caustics { get; set; } = true;

    /// <summary>
    ///   Bloody death bursts. Off = Thrive's original sparkle burst.
    /// </summary>
    public bool Gore { get; set; } = true;

    /// <summary>
    ///   Which version of MITOMA's controller defaults was merged into the saved controls
    ///   (see <see cref="MitomaPadDefaults"/>). 0 = never.
    /// </summary>
    public int PadDefaultsVersion { get; set; }

    /// <summary>
    ///   Changes a value, saves the file and tells listeners.
    /// </summary>
    public static void Set(Action<MitomaSettings> change)
    {
        change(Instance);
        Instance.Save();
        Changed?.Invoke();
    }

    public void Save()
    {
        using var file = FileAccess.Open(PATH, FileAccess.ModeFlags.Write);
        if (file == null)
        {
            GD.PrintErr("MITOMA: could not save ", PATH, ": ", FileAccess.GetOpenError());
            return;
        }

        file.StoreString(JsonSerializer.Serialize(this, new JsonSerializerOptions { WriteIndented = true }));
    }

    private static MitomaSettings Load()
    {
        if (!FileAccess.FileExists(PATH))
            return new MitomaSettings();

        try
        {
            using var file = FileAccess.Open(PATH, FileAccess.ModeFlags.Read);
            return JsonSerializer.Deserialize<MitomaSettings>(file.GetAsText()) ?? new MitomaSettings();
        }
        catch (Exception e)
        {
            GD.PrintErr("MITOMA: bad ", PATH, ", using defaults: ", e.Message);
            return new MitomaSettings();
        }
    }
}
