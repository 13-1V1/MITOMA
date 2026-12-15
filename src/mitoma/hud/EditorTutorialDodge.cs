// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>
///   Keeps the microbe/multicellular editor tutorial boxes off the organism statistics panel (right side). A box that
///   overlaps it slides left until clear, but never onto the parts list on the left. Position only; Thrive's tutorial
///   state is untouched.
/// </summary>
public static class EditorTutorialDodge
{
    private const float MARGIN = 16;

    // Half-width of the keep-out around the screen centre, where the edited cell sits
    private const float CELL_CLEARANCE = 90;

    // Narrowest a box may get before it gives up keeping clear of the cell
    private const float MIN_WIDTH = 260;

    private static readonly string[] EditorTutorialScenes =
    {
        "res://src/tutorial/microbe_editor/MicrobeEditorTutorialGUI.tscn",
        "res://src/tutorial/multicellular_editor/MulticellularEditorTutorialGUI.tscn",
    };

    private static readonly List<Control> Boxes = new();
    private static readonly List<Control> StatsPanels = new();
    private static readonly List<Control> LeftPanels = new();

    public static void OnDialogAdded(TutorialDialog dialog)
    {
        for (var parent = dialog.GetParent(); parent != null; parent = parent.GetParent())
        {
            if (EditorTutorialScenes.Contains(parent.SceneFilePath))
            {
                Boxes.Add(dialog);
                return;
            }
        }
    }

    public static void OnStatsPanelAdded(OrganismStatisticsPanel panel)
    {
        StatsPanels.Add(panel);

        // The parts list is the editor component's LeftPanel
        panel.Ready += () =>
        {
            for (var parent = panel.GetParent(); parent != null; parent = parent.GetParent())
            {
                if (parent.GetNodeOrNull("LeftPanel") is Control left)
                {
                    LeftPanels.Add(left);
                    return;
                }
            }
        };
    }

    /// <summary>Called every frame.</summary>
    public static void Update()
    {
        Boxes.RemoveAll(b => !GodotObject.IsInstanceValid(b));
        StatsPanels.RemoveAll(p => !GodotObject.IsInstanceValid(p));
        LeftPanels.RemoveAll(p => !GodotObject.IsInstanceValid(p));

        var stats = StatsPanels.Where(Shown).Select(p => p.GetGlobalRect()).ToList();
        if (stats.Count == 0)
            return;

        float leftLimit = LeftPanels.Where(Shown).Select(p => p.GetGlobalRect().End.X + MARGIN).DefaultIfEmpty(MARGIN)
            .Max();

        foreach (var box in Boxes)
        {
            if (!Shown(box))
                continue;

            var rect = box.GetGlobalRect();
            foreach (var panel in stats)
            {
                if (!rect.Grow(MARGIN / 2).Intersects(panel))
                    continue;

                // Room between the cell (screen centre) and the stats panel; narrow the box to fit if needed
                float cellRight = box.GetViewportRect().Size.X / 2 + CELL_CLEARANCE;
                float roomLeft = Mathf.Max(leftLimit, cellRight);
                float roomRight = panel.Position.X - MARGIN;
                float width = Mathf.Clamp(roomRight - roomLeft, MIN_WIDTH, rect.Size.X);
                if (width < rect.Size.X - 0.5f)
                {
                    // Thrive gives some boxes a fixed minimum width; drop it so the text wraps narrower and the
                    // box grows taller instead
                    // Same text area, narrower: grow the height to match (plus a little for wrap waste), within
                    // the screen
                    float maxHeight = box.GetViewportRect().Size.Y - MARGIN * 2;
                    float height = Mathf.Min(rect.Size.Y * rect.Size.X / width * 1.08f, maxHeight);
                    box.CustomMinimumSize = new Vector2(width, height);
                    box.Size = new Vector2(width, height);
                }

                var screen = box.GetViewportRect().Size;
                float x = Mathf.Max(roomRight - box.Size.X, leftLimit);
                float y = Mathf.Clamp(box.GlobalPosition.Y, MARGIN, Mathf.Max(MARGIN, screen.Y - MARGIN - box.Size.Y));
                if (!box.GlobalPosition.IsEqualApprox(new Vector2(x, y)))
                    box.GlobalPosition = new Vector2(x, y);

                break;
            }
        }
    }

    private static bool Shown(Control control)
    {
        return GodotObject.IsInstanceValid(control) && control.IsInsideTree() && control.IsVisibleInTree();
    }
}
