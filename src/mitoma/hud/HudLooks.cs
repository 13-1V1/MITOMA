// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Godot;

/// <summary>
///   One-time look tweaks applied as Thrive's HUD nodes enter the tree: brighter guide lines, a collapsed
///   "At Cursor" panel when it has nothing to show, and a smaller patch-name banner near the top.
/// </summary>
public static class HudLooks
{
    private const string GUIDE_LINE_SHADER = "res://shaders/mitoma/GuideLine.gdshader";

    // Thrive's line is 0.3 wide
    private const float GUIDE_LINE_WIDTH = 0.6f;

    // Banner: Thrive centers it at mid-screen with a 55 px font
    private const float BANNER_ANCHOR_Y = 0.13f;
    private const float BANNER_HALF_HEIGHT = 40.0f;
    private const int BANNER_FONT_SIZE = 34;

    // Tutorial slot is 16 + ~270 wide; At Cursor is 260 wide plus margin
    private const float BANNER_SIDE_CLEARANCE = 300.0f;

    private static ShaderMaterial? guideLineMaterial;

    public static void OnGuideLineAdded(GuidanceLine line)
    {
        guideLineMaterial ??= new ShaderMaterial { Shader = GD.Load<Shader>(GUIDE_LINE_SHADER) };
        line.MaterialOverride = guideLineMaterial;
        line.LineWidth = GUIDE_LINE_WIDTH;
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
}
