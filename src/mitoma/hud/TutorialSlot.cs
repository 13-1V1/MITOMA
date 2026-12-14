// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>
///   Moves the microbe-stage tutorial boxes from the crowded right edge to one slot at the top left, and shows
///   only the newest one there. Older boxes are hidden by look only (scale and alpha), never by Visible, so
///   Thrive's tutorial state is untouched; they come back when the newer box closes.
/// </summary>
public static class TutorialSlot
{
    private const string MICROBE_TUTORIAL_SCENE = "res://src/tutorial/microbe_stage/MicrobeTutorialGUI.tscn";

    // Left margin, and top margin below the window title bar, at the 1280x720 base size
    private static readonly Vector2 SlotPosition = new(16, 44);

    private static readonly List<TutorialDialog> SlotMembers = new();
    private static readonly List<TutorialDialog> ShowOrder = new();
    private static readonly HashSet<TutorialDialog> Suppressed = new();

    public static void OnNodeAdded(TutorialDialog dialog)
    {
        if (!IsInMicrobeTutorialGui(dialog))
            return;

        // Only the boxes Thrive parks at the middle of the right edge; others point at specific HUD parts
        bool rightMiddle = Mathf.IsEqualApprox(dialog.AnchorLeft, 1.0f) && dialog.AnchorTop is >= 0.4f and <= 0.55f;
        if (!rightMiddle)
            return;

        var size = new Vector2(dialog.OffsetRight - dialog.OffsetLeft, dialog.OffsetBottom - dialog.OffsetTop);
        dialog.AnchorLeft = dialog.AnchorRight = dialog.AnchorTop = dialog.AnchorBottom = 0;
        dialog.OffsetLeft = SlotPosition.X;
        dialog.OffsetTop = SlotPosition.Y;
        dialog.OffsetRight = SlotPosition.X + size.X;
        dialog.OffsetBottom = SlotPosition.Y + size.Y;
        dialog.GrowHorizontal = Control.GrowDirection.End;
        dialog.GrowVertical = Control.GrowDirection.End;

        SlotMembers.Add(dialog);
    }

    /// <summary>Called every frame: keeps only the newest visible box showing.</summary>
    public static void Update()
    {
        SlotMembers.RemoveAll(d => !GodotObject.IsInstanceValid(d));
        ShowOrder.RemoveAll(d => !GodotObject.IsInstanceValid(d));
        Suppressed.RemoveWhere(d => !GodotObject.IsInstanceValid(d));

        foreach (var dialog in SlotMembers)
        {
            bool visible = dialog.IsVisibleInTree();

            if (visible && !ShowOrder.Contains(dialog))
            {
                ShowOrder.Add(dialog);
            }
            else if (!visible && ShowOrder.Remove(dialog))
            {
                if (Suppressed.Remove(dialog))
                    Restore(dialog);
            }
        }

        var top = ShowOrder.LastOrDefault();

        foreach (var dialog in ShowOrder)
        {
            if (dialog == top)
            {
                if (Suppressed.Remove(dialog))
                    Restore(dialog);
            }
            else
            {
                Suppressed.Add(dialog);
                dialog.Scale = Vector2.Zero;
                dialog.Modulate = new Color(dialog.Modulate, 0);
            }
        }
    }

    private static void Restore(TutorialDialog dialog)
    {
        dialog.Scale = Vector2.One;
        dialog.Modulate = new Color(dialog.Modulate, 1);
    }

    private static bool IsInMicrobeTutorialGui(Node node)
    {
        for (var parent = node.GetParent(); parent != null; parent = parent.GetParent())
        {
            if (parent.SceneFilePath == MICROBE_TUTORIAL_SCENE)
                return true;
        }

        return false;
    }
}
