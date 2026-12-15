// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Arch.Core.Extensions;
using Components;
using Godot;

/// <summary>
///   One short always-on line at the top of the microbe HUD saying what to do next, for players who have closed or
///   already seen the tutorials. Reads only state the game already shows (editor button, reproduction ring, ATP);
///   it changes nothing. Hidden while a next-step tutorial box is on screen, so the two never say the same thing twice.
/// </summary>
public static class GoalLine
{
    private const string KEY_PROMPT_SCENE = "res://src/gui_common/KeyPrompt.tscn";
    private const float LOW_ENERGY = 0.25f;
    private const float TOP = 10;
    private const float GAP = 12;

    private static float lastBottom = TOP + 40;
    private static PanelContainer? panel;
    private static Label? label;
    private static KeyPrompt? keyPrompt;
    private static MicrobeHUD? hud;
    private static EditorEntryButton? editorButton;
    private static TextureProgressBar? ammoniaBar;
    private static TextureProgressBar? phosphateBar;

    public enum Goal
    {
        None,
        Evolve,
        ReleaseGamete,
        LowEnergy,
        Grow,
        Respawning,
        Poisoned,
    }

    /// <summary>
    ///   Lowest screen Y the line uses, plus a gap; boxes placed under the line start here even while it is hidden
    ///   for a moment, so it never reappears pressed against them.
    /// </summary>
    public static float ReservedBottom => lastBottom + GAP;

    /// <summary>The goal currently shown, for tests.</summary>
    public static Goal Current { get; private set; }

    /// <summary>The line's text, for tests.</summary>
    public static string Text => panel is { Visible: true } && label != null ? label.Text : string.Empty;

    /// <summary>Screen rect of the line while it is shown, so tutorial boxes keep clear of it.</summary>
    public static Rect2? Rect =>
        panel != null && GodotObject.IsInstanceValid(panel) && panel.IsInsideTree() && panel.IsVisibleInTree() ?
            panel.GetGlobalRect() :
            null;

    public static void OnHudAdded(MicrobeHUD microbeHud)
    {
        hud = microbeHud;
        microbeHud.Ready += () => Build(microbeHud);
    }

    /// <summary>Called every frame.</summary>
    public static void Update()
    {
        if (panel == null || !GodotObject.IsInstanceValid(panel) || hud == null || !GodotObject.IsInstanceValid(hud))
        {
            panel = null;
            Current = Goal.None;
            return;
        }

        // The stage (and its HUD) leaves the tree while the editor is open
        if (!hud.IsInsideTree())
        {
            Current = Goal.None;
            return;
        }

        Current = PickGoal(out float growth);

        bool show = Current != Goal.None && !TutorialSlot.GoalBoxDrawn;
        panel.Visible = show;
        if (!show)
            return;

        switch (Current)
        {
            case Goal.Evolve:
                SetLine(Localization.Translate("MITOMA_GOAL_EVOLVE"), true);
                break;
            case Goal.ReleaseGamete:
                SetLine(Localization.Translate("MITOMA_GOAL_GAMETE"), true);
                break;
            case Goal.LowEnergy:
                SetLine(Localization.Translate(StarterHelp.Guiding ? "MITOMA_GOAL_STARVING" : "MITOMA_GOAL_LOW_ENERGY"),
                    false);
                break;
            case Goal.Poisoned:
                SetLine(Localization.Translate("MITOMA_GOAL_POISONED"), false);
                break;
            case Goal.Respawning:
                SetLine(Localization.Translate("MITOMA_GOAL_RESPAWN"), false);
                break;
            case Goal.Grow:
                SetLine(Localization.Translate("MITOMA_GOAL_GROW").FormatSafe(Mathf.RoundToInt(growth * 100)),
                    false);
                break;
        }

        // Keep centred as the text width changes
        panel.ResetSize();
        panel.Position = new Vector2((panel.GetViewportRect().Size.X - panel.Size.X) / 2, TOP);
        lastBottom = Mathf.Max(lastBottom, TOP + panel.Size.Y);
    }

    private static Goal PickGoal(out float growth)
    {
        growth = 0;

        if (hud!.GetParent() is not MicrobeStage stage || stage.MovingToEditor)
            return Goal.None;

        // Dead: say a new cell is coming, unless a blocking window (extinction) is up
        if (!stage.HasAlivePlayer)
            return ModalManager.Instance.IsTopMostPopupExclusive ? Goal.None : Goal.Respawning;

        // Hurting is more urgent than anything else on the line
        if (StarterHelp.Poisoned)
            return Goal.Poisoned;

        if (editorButton != null && GodotObject.IsInstanceValid(editorButton) && !editorButton.Disabled)
            return stage.PlayerUsesSexualReproduction() ? Goal.ReleaseGamete : Goal.Evolve;

        var player = stage.Player;
        if (player.Has<CompoundStorage>())
        {
            var compounds = player.Get<CompoundStorage>().Compounds;
            float capacity = compounds.GetCapacityForCompound(Compound.ATP);
            if (capacity > 0 && compounds.GetCompoundAmount(Compound.ATP) / capacity < LOW_ENERGY)
                return Goal.LowEnergy;
        }

        // Low on stored sugar and the guide is pointing at food: say so before energy crashes
        if (StarterHelp.Guiding)
            return Goal.LowEnergy;

        if (ammoniaBar != null && phosphateBar != null)
        {
            growth = (float)((ammoniaBar.Value / ammoniaBar.MaxValue + phosphateBar.Value / phosphateBar.MaxValue) /
                2);
        }

        return Goal.Grow;
    }

    private static void SetLine(string text, bool withKey)
    {
        if (label!.Text != text)
            label.Text = text;

        keyPrompt!.Visible = withKey;
    }

    private static void Build(MicrobeHUD microbeHud)
    {
        editorButton = microbeHud.FindChild("EditorButton", true, false) as EditorEntryButton;
        ammoniaBar = editorButton?.GetNodeOrNull<TextureProgressBar>("ReproductionBar/AmmoniaReproductionBar");
        phosphateBar = editorButton?.GetNodeOrNull<TextureProgressBar>("ReproductionBar/PhosphateReproductionBar");

        panel = new PanelContainer
        {
            Name = "MitomaGoalLine",
            MouseFilter = Control.MouseFilterEnum.Ignore,
            Visible = false,
        };

        var style = new StyleBoxFlat
        {
            BgColor = new Color(0.04f, 0.03f, 0.03f, 0.78f),
            BorderColor = new Color(0.76f, 0.72f, 0.35f, 0.9f),
            ContentMarginLeft = 14,
            ContentMarginRight = 14,
            ContentMarginTop = 4,
            ContentMarginBottom = 4,
        };
        style.SetBorderWidthAll(0);
        style.BorderWidthBottom = 2;
        style.SetCornerRadiusAll(3);
        panel.AddThemeStyleboxOverride("panel", style);

        var row = new HBoxContainer { MouseFilter = Control.MouseFilterEnum.Ignore };
        row.AddThemeConstantOverride("separation", 8);
        panel.AddChild(row);

        label = new Label { MouseFilter = Control.MouseFilterEnum.Ignore, VerticalAlignment = VerticalAlignment.Center };
        label.AddThemeFontSizeOverride("font_size", 20);
        label.AddThemeColorOverride("font_color", new Color(0.9f, 0.87f, 0.8f));
        row.AddChild(label);

        keyPrompt = GD.Load<PackedScene>(KEY_PROMPT_SCENE).Instantiate<KeyPrompt>();
        keyPrompt.Name = "GoalKey";
        keyPrompt.ActionName = "g_reproduce";
        keyPrompt.ShowPress = false;
        keyPrompt.CustomMinimumSize = new Vector2(28, 28);
        keyPrompt.Visible = false;
        row.AddChild(keyPrompt);

        microbeHud.AddChild(panel);
    }
}
