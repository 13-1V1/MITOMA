// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Godot;

/// <summary>
///   Autoload that tidies Thrive's HUD without editing Thrive's scenes: it watches nodes entering the tree and
///   hands the ones it cares about to <see cref="HudLooks"/>, <see cref="TutorialSlot"/>, <see cref="GoalLine"/>
///   and <see cref="OverlayPlacement"/>.
/// </summary>
public partial class HudTidy : Node
{
    public override void _Ready()
    {
        ProcessMode = ProcessModeEnum.Always;
        GetTree().NodeAdded += OnNodeAdded;

        // Autoloads that came before this one were added before we started watching
        if (GetTree().Root.FindChild("SaveStatusOverlay", true, false) is SaveStatusOverlay overlay)
            OverlayPlacement.OnSaveOverlayAdded(overlay);
    }

    public override void _ExitTree()
    {
        GetTree().NodeAdded -= OnNodeAdded;
    }

    public override void _Input(InputEvent @event)
    {
        PadRumble.OnInput(@event);
    }

    public override void _Process(double delta)
    {
        TutorialSlot.Update();
        HudLooks.Update();
        GoalLine.Update();
        OverlayPlacement.Update();
        EditorTutorialDodge.Update();
        StarterHelp.Update(delta);
        PadRumble.Update(delta);
        Heritage.Update(delta);
    }

    private static void OnNodeAdded(Node node)
    {
        switch (node)
        {
            case TutorialDialog dialog:
                TutorialSlot.OnNodeAdded(dialog);
                EditorTutorialDodge.OnDialogAdded(dialog);
                HudLooks.OnTutorialDialogAdded(dialog);
                Heritage.OnTutorialDialogAdded(dialog);
                break;
            case FossilisationDialog fossilDialog:
                ShareSpecimen.OnFossilDialogAdded(fossilDialog);
                break;
            case ThriveopediaMuseumPage museumPage:
                ShareSpecimen.OnMuseumPageAdded(museumPage);
                break;
            case MulticellularEditor multicellularEditor:
                multicellularEditor.Ready += () => Heritage.OnEditorReady(multicellularEditor);
                break;
            case GuidanceLine line:
                HudLooks.OnGuideLineAdded(line);
                break;
            case MicrobeStage microbeStage:
                StarterHelp.OnStageAdded(microbeStage);
                PadRumble.OnStageAdded(microbeStage);
                break;
            case MicrobeHUD microbeHud:
                GoalLine.OnHudAdded(microbeHud);
                TutorialSlot.OnHudAdded(microbeHud);
                HudLooks.OnHudAdded(microbeHud);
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
            case OrganismStatisticsPanel statsPanel:
                EditorTutorialDodge.OnStatsPanelAdded(statsPanel);
                break;
            case SaveStatusOverlay overlay:
                OverlayPlacement.OnSaveOverlayAdded(overlay);
                break;
            case Label label:
                OverlayPlacement.OnLabelAdded(label);
                break;
        }
    }
}
