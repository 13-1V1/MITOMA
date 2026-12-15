// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Godot;

/// <summary>
///   Moves two of Thrive's screen-wide notices out of the way of the HUD:
///   <list type="bullet">
///     <item>"Saving succeeded" (centre of the top half) drops to just below the cell, clear of the message lines.</item>
///     <item>
///       "No longer eligible for achievements" slides up over the health/ATP bars. Thrive animates its position, so
///       instead of fighting the animation the original is made see-through and a twin label shows the same text
///       above the hotbar while the original is up.
///     </item>
///   </list>
/// </summary>
public static class OverlayPlacement
{
    private const string NOTICE_SCENE = "res://src/general/achievements/AchievementsNotEligibleNotice.tscn";

    // Saving text band, as fractions of screen height: below the cell, above the hotbar
    private const float SAVE_TOP = 0.56f;
    private const float SAVE_BOTTOM = 0.72f;

    // Twin notice bottom edge, up from the screen bottom (clears the hotbar and bottom bar)
    private const float NOTICE_LIFT = 96;

    private static Label? notice;
    private static Label? twin;

    public static void OnSaveOverlayAdded(SaveStatusOverlay overlay)
    {
        if (overlay.GetNodeOrNull<Control>("CenterContainer") is not { } band)
            return;

        band.AnchorTop = SAVE_TOP;
        band.AnchorBottom = SAVE_BOTTOM;
        band.OffsetTop = band.OffsetBottom = 0;
    }

    public static void OnLabelAdded(Label label)
    {
        if (label.SceneFilePath != NOTICE_SCENE)
            return;

        notice = label;
        label.SelfModulate = new Color(label.SelfModulate, 0);

        twin = new Label
        {
            Name = "MitomaAchievementsNotice",
            Text = label.Text,
            LabelSettings = label.LabelSettings,
            HorizontalAlignment = HorizontalAlignment.Center,
            MouseFilter = Control.MouseFilterEnum.Ignore,
            Visible = false,
        };

        label.Ready += () => label.GetParent().AddChild(twin);
    }

    /// <summary>Called every frame.</summary>
    public static void Update()
    {
        if (notice == null || twin == null || !GodotObject.IsInstanceValid(notice) ||
            !GodotObject.IsInstanceValid(twin) || !twin.IsInsideTree())
        {
            return;
        }

        bool show = notice.IsVisibleInTree() && notice.Modulate.A > 0.01f;
        twin.Visible = show;
        if (!show)
            return;

        // Follow Thrive's fade but not its position
        twin.Modulate = notice.Modulate;
        twin.Text = notice.Text;
        twin.ResetSize();
        var screen = twin.GetViewportRect().Size;
        twin.Position = new Vector2((screen.X - twin.Size.X) / 2, screen.Y - NOTICE_LIFT - twin.Size.Y);
    }
}
