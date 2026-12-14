// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Godot;

/// <summary>
///   Autoload that tidies Thrive's HUD without editing Thrive's scenes: it watches nodes entering the tree and
///   hands the ones it cares about to <see cref="HudLooks"/> and <see cref="TutorialSlot"/>.
/// </summary>
public partial class HudTidy : Node
{
    public override void _Ready()
    {
        ProcessMode = ProcessModeEnum.Always;
        GetTree().NodeAdded += OnNodeAdded;
    }

    public override void _ExitTree()
    {
        GetTree().NodeAdded -= OnNodeAdded;
    }

    public override void _Process(double delta)
    {
        TutorialSlot.Update();
        HudLooks.Update();
        GoalLine.Update();
    }

    private static void OnNodeAdded(Node node)
    {
        switch (node)
        {
            case TutorialDialog dialog:
                TutorialSlot.OnNodeAdded(dialog);
                break;
            case GuidanceLine line:
                HudLooks.OnGuideLineAdded(line);
                break;
            case MicrobeHUD microbeHud:
                GoalLine.OnHudAdded(microbeHud);
                TutorialSlot.OnHudAdded(microbeHud);
                break;
            case HUDMessages messages:
                TutorialSlot.SetMessages(messages);
                break;
            case MouseHoverPanel panel:
                HudLooks.OnHoverPanelAdded(panel);
                TutorialSlot.AddObstacle(panel);
                break;
            case EnvironmentPanel or CompoundPanels or ProcessPanel:
                TutorialSlot.AddObstacle((Control)node);
                break;
            case PatchNameOverlay banner:
                HudLooks.OnPatchBannerAdded(banner);
                break;
        }
    }
}
