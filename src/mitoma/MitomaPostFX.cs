// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Collections.Generic;
using System.Text.Json;
using Godot;

/// <summary>
///   MITOMA's full-screen look for the microbe stage. Picks a color grade for
///   the current biome (simulation_parameters/mitoma/biome_grades.json), blends
///   to it smoothly, and applies the player's toggles from MitomaSettings.
///   Reads the stage only; never changes game state.
/// </summary>
public partial class MitomaPostFX : Control
{
    private const string GRADES_PATH = "res://simulation_parameters/mitoma/biome_grades.json";
    private const float CHECK_INTERVAL = 0.5f;

    // Seconds to blend fully into a new biome's grade.
    private const float BLEND_TIME = 2.0f;

    private const float VIGNETTE = 0.45f;
    private const float GRAIN = 0.045f;
    private const float CAUSTICS = 0.05f;

    private readonly Dictionary<string, Grade> grades = new();

    private ShaderMaterial material = null!;
    private Grade current;
    private Grade target;
    private string? currentBiome;
    private float checkTimer;

    /// <summary>
    ///   Biome to grade for when not inside a microbe stage (sandbox scenes).
    /// </summary>
    [Export]
    public string? ForcedBiome { get; set; }

    public override void _Ready()
    {
        material = (ShaderMaterial)GetNode<ColorRect>("Filter").Material;
        LoadGrades();
        current = target = GradeFor(null);
        ApplyGrade(current);
        ApplySettings();
        MitomaSettings.Changed += ApplySettings;
    }

    public override void _ExitTree()
    {
        MitomaSettings.Changed -= ApplySettings;
    }

    public override void _Process(double delta)
    {
        checkTimer -= (float)delta;
        if (checkTimer <= 0)
        {
            checkTimer = CHECK_INTERVAL;
            var biome = CurrentBiome();
            if (biome != currentBiome)
            {
                currentBiome = biome;
                target = GradeFor(biome);
                GD.Print("MITOMA grade: ", biome ?? "default");
            }
        }

        if (!current.Equals(target))
        {
            current = Grade.MoveTowards(current, target, (float)delta / BLEND_TIME);
            ApplyGrade(current);
        }
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
            material?.Dispose();

        base.Dispose(disposing);
    }

    private string? CurrentBiome()
    {
        // The filter lives inside the stage scene, so the stage is our parent
        // (microbe/multicellular or Macroscopic).
        if (GetParent() is StageBase stage)
            return stage.CurrentGame?.GameWorld.Map.CurrentPatch?.Background;

        return string.IsNullOrEmpty(ForcedBiome) ? null : ForcedBiome;
    }

    private void ApplySettings()
    {
        var s = MitomaSettings.Instance;
        material.SetShaderParameter("gradeEnabled", s.ColorGrade);
        material.SetShaderParameter("vignette", s.Vignette ? VIGNETTE : 0.0f);
        material.SetShaderParameter("grain", s.FilmGrain ? GRAIN : 0.0f);
        material.SetShaderParameter("caustics", s.Caustics ? CAUSTICS : 0.0f);
    }

    private void ApplyGrade(Grade g)
    {
        material.SetShaderParameter("tint", g.Tint);
        material.SetShaderParameter("exposure", g.Exposure);
        material.SetShaderParameter("saturation", g.Saturation);
        material.SetShaderParameter("contrast", g.Contrast);
    }

    private Grade GradeFor(string? biome)
    {
        if (biome != null && grades.TryGetValue(biome, out var g))
            return g;

        return grades.TryGetValue("default", out var d) ? d : new Grade(new Vector3(1, 1, 1), 1, 1, 1);
    }

    private void LoadGrades()
    {
        using var file = FileAccess.Open(GRADES_PATH, FileAccess.ModeFlags.Read);
        if (file == null)
        {
            GD.PrintErr("MITOMA: missing ", GRADES_PATH);
            return;
        }

        using var doc = JsonDocument.Parse(file.GetAsText());
        foreach (var entry in doc.RootElement.EnumerateObject())
        {
            var v = entry.Value;
            var t = v.GetProperty("Tint");
            grades[entry.Name] = new Grade(
                new Vector3(t[0].GetSingle(), t[1].GetSingle(), t[2].GetSingle()),
                v.GetProperty("Exposure").GetSingle(),
                v.GetProperty("Saturation").GetSingle(),
                v.GetProperty("Contrast").GetSingle());
        }
    }

    private readonly record struct Grade(Vector3 Tint, float Exposure, float Saturation, float Contrast)
    {
        public static Grade MoveTowards(Grade from, Grade to, float step)
        {
            return new Grade(
                from.Tint.MoveToward(to.Tint, step),
                Mathf.MoveToward(from.Exposure, to.Exposure, step),
                Mathf.MoveToward(from.Saturation, to.Saturation, step),
                Mathf.MoveToward(from.Contrast, to.Contrast, step));
        }
    }
}
