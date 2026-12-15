// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Collections.Generic;
using Arch.Core.Extensions;
using Components;
using Godot;

/// <summary>
///   One-time look tweaks applied as Thrive's HUD nodes enter the tree: brighter guide lines, a collapsed
///   "At Cursor" panel when it has nothing to show, and a smaller patch-name banner near the top.
/// </summary>
public static class HudLooks
{
    private const float WELCOME_HEIGHT = 330;

    private const string GUIDE_LINE_SHADER = "res://shaders/mitoma/GuideLine.gdshader";

    // Half-width of the wedge's base; Thrive's is 0.3
    private const float GUIDE_LINE_WIDTH = 0.45f;

    // Banner: Thrive centers it at mid-screen with a 55 px font
    private const float BANNER_ANCHOR_Y = 0.145f;
    private const float BANNER_HALF_HEIGHT = 40.0f;
    private const int BANNER_FONT_SIZE = 34;

    // Tutorial slot is 16 + ~270 wide; At Cursor is 260 wide plus margin
    private const float BANNER_SIDE_CLEARANCE = 300.0f;

    private static readonly List<GuidanceLine> GuideLines = new();

    private static ShaderMaterial? guideLineMaterial;

    public static void OnGuideLineAdded(GuidanceLine line)
    {
        guideLineMaterial ??= new ShaderMaterial { Shader = GD.Load<Shader>(GUIDE_LINE_SHADER) };
        line.MaterialOverride = guideLineMaterial;
        line.LineWidth = GUIDE_LINE_WIDTH;
        GuideLines.Add(line);
    }

    /// <summary>Called every frame: keeps each guide line's fade-in ring just outside the player's membrane.</summary>
    public static void Update()
    {
        GuideLines.RemoveAll(l => !GodotObject.IsInstanceValid(l));

        foreach (var line in GuideLines)
        {
            if (!line.Visible)
                continue;

            line.SetInstanceShaderParameter("line_start", line.LineStart);
            line.SetInstanceShaderParameter("cell_radius", PlayerRadius(line));
        }
    }

    /// <summary>
    ///   Thrive toggles the NothingHere container itself; hiding only its label leaves the panel as a title bar
    ///   whenever there's nothing under the cursor.
    /// </summary>
    public static void OnHoverPanelAdded(MouseHoverPanel panel)
    {
        var label = panel.GetNodeOrNull<Control>("MarginContainer/VBoxContainer/NothingHere/NothingHereLabel");
        if (label != null)
            label.Visible = false;
    }

    /// <summary>
    ///   The welcome box was sized for Thrive's long intro; MITOMA's is a few lines, so let it shrink to fit.
    /// </summary>
    public static void OnTutorialDialogAdded(TutorialDialog dialog)
    {
        if (dialog.Name != "MicrobeWelcome")
            return;

        dialog.CustomMinimumSize = new Vector2(dialog.CustomMinimumSize.X, WELCOME_HEIGHT);
    }

    /// <summary>True if any guide line other than <paramref name="except"/> is on screen.</summary>
    public static bool OtherGuideLineShowing(GuidanceLine except)
    {
        foreach (var other in GuideLines)
        {
            if (other != except && GodotObject.IsInstanceValid(other) && other.IsInsideTree() && other.Visible)
                return true;
        }

        return false;
    }

    /// <summary>
    ///   Fossil buttons float over creatures when paused. Thrive draws their layer last, so one can sit on top of a
    ///   panel; drawing it first puts the panels on top instead.
    /// </summary>
    public static void OnHudAdded(Control hud)
    {
        hud.Ready += () =>
        {
            if (hud.GetNodeOrNull("FossilisationButtonLayer") is { } layer)
                hud.MoveChild(layer, 0);
        };
    }

    public static void OnPatchBannerAdded(PatchNameOverlay banner)
    {
        banner.AnchorTop = banner.AnchorBottom = BANNER_ANCHOR_Y;
        banner.OffsetTop = -BANNER_HALF_HEIGHT;
        banner.OffsetBottom = BANNER_HALF_HEIGHT;
        banner.CustomMinimumSize = new Vector2(0, BANNER_HALF_HEIGHT * 2);

        // Leave the top-left tutorial slot and the top-right At Cursor panel uncovered
        banner.OffsetLeft = BANNER_SIDE_CLEARANCE;
        banner.OffsetRight = -BANNER_SIDE_CLEARANCE;

        var label = banner.GetNodeOrNull<Label>("VBoxContainer/PatchLabel");
        if (label?.LabelSettings != null)
        {
            // Copy so the shared font resource used elsewhere keeps its size
            var settings = (LabelSettings)label.LabelSettings.Duplicate();
            settings.FontSize = BANNER_FONT_SIZE;
            label.LabelSettings = settings;
        }
    }

    private static float PlayerRadius(Node line)
    {
        for (var node = line.GetParent(); node != null; node = node.GetParent())
        {
            if (node is MicrobeStage { HasAlivePlayer: true } stage && stage.Player.Has<CellProperties>())
                return stage.Player.Get<CellProperties>().Radius;
        }

        return 0;
    }
}
