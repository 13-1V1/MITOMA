// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>
///   Sorts the microbe-stage tutorial boxes Thrive parks at the middle of the right edge into two lanes so a box
///   telling the player what to do next is never covered by a background-info box:
///   <list type="bullet">
///     <item>Goal lane: next-step boxes (find glucose, collect ammonia/phosphate, leave the colony...).</item>
///     <item>Info lane: background facts. "Press this button" boxes outrank info boxes here.</item>
///   </list>
///   Each lane draws one box: the highest priority, then the newest. Others are hidden by look only (scale and
///   alpha), never by Visible, so Thrive's tutorial state is untouched; they return when the covering box closes.
///   Each frame the drawn boxes take the first spot clear of the open HUD panels (see <see cref="Place"/>).
/// </summary>
public static class TutorialSlot
{
    private const string MICROBE_TUTORIAL_SCENE = "res://src/tutorial/microbe_stage/MicrobeTutorialGUI.tscn";

    // Gap kept from screen edges and other panels, and the top margin below a window title bar
    private const float MARGIN = 16;
    private const float TOP = 44;

    // Next-step boxes
    private static readonly HashSet<string> GoalBoxes = new()
    {
        "MicrobeMovementTutorial", "GlucoseTutorial", "ReproductionTutorial", "LeaveColonyTutorial",
        "OpenProcessPanelTutorial", "EngulfedTutorial", "UnbindTutorial",
    };

    // "Press this button" boxes: prefer Thrive's spot near the button and win the info lane
    private static readonly HashSet<string> ButtonBoxes = new()
    {
        "EditorButtonTutorial", "BecomeMulticellularTutorial",
    };

    private static readonly Lane GoalLane = new();
    private static readonly Lane InfoLane = new();

    // Thrive's own position for each info box, as offsets from the right edge and vertical middle
    private static readonly Dictionary<Control, Vector2> RightMiddleHome = new();

    // HUD panels the boxes keep clear of
    private static readonly List<Control> Obstacles = new();
    private static readonly List<Control> BottomRightPieces = new();
    private static Control? messages;

    /// <summary>True while a next-step tutorial box is fully on screen.</summary>
    public static bool GoalBoxDrawn => GoalLane.Top is { } top && GodotObject.IsInstanceValid(top) &&
        top.Scale.X > 0.5f && top.Modulate.A > 0.5f;

    public static void OnNodeAdded(TutorialDialog dialog)
    {
        if (!IsInMicrobeTutorialGui(dialog))
            return;

        // Only the boxes Thrive parks mid-right; others point at specific HUD parts and are left alone
        bool rightMiddle = Mathf.IsEqualApprox(dialog.AnchorLeft, 1.0f) && dialog.AnchorTop is >= 0.4f and <= 0.55f;
        if (!rightMiddle)
            return;

        // Anchor-relative offsets: the anchor point is (right edge, AnchorTop of the height)
        RightMiddleHome[dialog] = new Vector2(dialog.OffsetLeft, dialog.OffsetTop);
        var size = new Vector2(dialog.OffsetRight - dialog.OffsetLeft, dialog.OffsetBottom - dialog.OffsetTop);
        float anchorTop = dialog.AnchorTop;

        dialog.AnchorLeft = dialog.AnchorRight = dialog.AnchorTop = dialog.AnchorBottom = 0;
        dialog.GrowHorizontal = Control.GrowDirection.End;
        dialog.GrowVertical = Control.GrowDirection.End;
        dialog.OffsetRight = dialog.OffsetLeft + size.X;
        dialog.OffsetBottom = dialog.OffsetTop + size.Y;
        dialog.SetMeta("mitoma_anchor_top", anchorTop);

        string boxName = BoxName(dialog);

        if (GoalBoxes.Contains(boxName))
        {
            GoalLane.Add(dialog, 0);
        }
        else
        {
            InfoLane.Add(dialog, ButtonBoxes.Contains(boxName) ? 1 : 0);
        }
    }

    /// <summary>Health, ATP, population and editor button: the bottom-right pieces boxes must not cover.</summary>
    public static void OnHudAdded(Control hud)
    {
        hud.Ready += () =>
        {
            if (hud.GetNodeOrNull("BottomRight") is not { } bottomRight)
                return;

            foreach (var child in bottomRight.GetChildren())
            {
                if (child is Control piece)
                {
                    AddObstacle(piece);
                    BottomRightPieces.Add(piece);
                }
            }
        };
    }

    /// <summary>The centred message strip ("Editor is now ready..."); boxes keep clear of the text itself.</summary>
    public static void SetMessages(Control strip)
    {
        messages = strip;
    }

    /// <summary>Registers a HUD panel the tutorial boxes should not cover.</summary>
    public static void AddObstacle(Control panel)
    {
        Obstacles.Add(panel);
    }

    /// <summary>Called every frame.</summary>
    public static void Update()
    {
        Obstacles.RemoveAll(o => !GodotObject.IsInstanceValid(o));
        BottomRightPieces.RemoveAll(o => !GodotObject.IsInstanceValid(o));
        foreach (var gone in RightMiddleHome.Keys.Where(d => !GodotObject.IsInstanceValid(d)).ToList())
            RightMiddleHome.Remove(gone);

        GoalLane.Update();
        InfoLane.Update();

        var blocked = Obstacles.Where(Shown).Select(o => o.GetGlobalRect()).ToList();
        if (GoalLine.Rect is { } goalLine)
            blocked.Add(goalLine);

        blocked.AddRange(MessageTextRects());

        if (GoalLane.Top is { } goal && Shown(goal))
        {
            Place(goal, GoalSpots(goal), blocked);
            blocked.Add(new Rect2(goal.Position, goal.Size));
        }

        if (InfoLane.Top is { } info && Shown(info))
            Place(info, InfoSpots(info), blocked);
    }

    /// <summary>Which lane a box is in, for tests: "goal", "info" or null.</summary>
    public static string? LaneOf(Control dialog)
    {
        if (GoalLane.Has(dialog))
            return "goal";

        return InfoLane.Has(dialog) ? "info" : null;
    }

    private static IEnumerable<Vector2> GoalSpots(Control box)
    {
        var screen = box.GetViewportRect().Size;
        yield return new Vector2(MARGIN, TOP);
        yield return new Vector2((screen.X - box.Size.X) / 2, Mathf.Max(TOP, GoalLine.ReservedBottom));
    }

    private static IEnumerable<Vector2> InfoSpots(Control box)
    {
        var screen = box.GetViewportRect().Size;
        var home = RightMiddleHome.GetValueOrDefault(box);
        float anchorTop = (float)box.GetMeta("mitoma_anchor_top", 0.5f);
        float rightX = screen.X + home.X;
        float homeY = screen.Y * anchorTop + home.Y;

        // Right edge, slid up or down to fit between At Cursor and the health/ATP/population pieces
        var hover = Obstacles.FirstOrDefault(o => o is MouseHoverPanel && Shown(o));
        float highest = hover != null ? hover.GetGlobalRect().End.Y + MARGIN * 2 : GoalLine.ReservedBottom;
        float lowest = BottomRightPieces.Where(Shown)
            .Select(p => p.GetGlobalRect().Position.Y).DefaultIfEmpty(screen.Y).Min() - MARGIN * 2 - box.Size.Y;
        yield return new Vector2(rightX, lowest >= highest ? Mathf.Clamp(homeY, highest, lowest) : homeY);

        // No room on the right: beside At Cursor, well below the goal line; never across the top centre
        if (hover != null)
        {
            float belowLine = Mathf.Max(TOP, GoalLine.ReservedBottom);
            float besideX = hover.GetGlobalRect().Position.X - MARGIN * 2 - box.Size.X;
            yield return new Vector2(besideX, belowLine);

            // ...or below the message strip if a message is showing there
            float belowMessages = MessageTextRects().Select(r => r.End.Y).DefaultIfEmpty(belowLine).Max();
            yield return new Vector2(besideX, Mathf.Max(belowLine, belowMessages + MARGIN * 2));
        }
    }

    // On screen right now; false while the stage is out of the tree (editor open), where measuring errors
    private static bool Shown(Control control)
    {
        return GodotObject.IsInstanceValid(control) && control.IsInsideTree() && control.IsVisibleInTree();
    }

    // Each message label spans the full width with centred text; only the text part counts
    private static IEnumerable<Rect2> MessageTextRects()
    {
        if (messages == null || !Shown(messages))
            yield break;

        foreach (var child in messages.GetChildren())
        {
            if (child is not Label { Visible: true } line || string.IsNullOrEmpty(line.Text))
                continue;

            // Labels wrap, so their minimum width says nothing; measure the text with its font
            var font = line.LabelSettings?.Font ?? line.GetThemeFont("font");
            int fontSize = line.LabelSettings?.FontSize ?? line.GetThemeFontSize("font_size");
            var rect = line.GetGlobalRect();
            float width = Mathf.Min(font.GetStringSize(line.Text, HorizontalAlignment.Left, -1, fontSize).X + MARGIN,
                rect.Size.X);
            yield return new Rect2(rect.GetCenter().X - width / 2, rect.Position.Y, width, rect.Size.Y);
        }
    }

    /// <summary>
    ///   Moves the box to the first spot that covers no blocked rect; if none is clear, the spot that covers least.
    /// </summary>
    private static void Place(Control box, IEnumerable<Vector2> spots, List<Rect2> blocked)
    {
        var spotList = spots.ToList();
        var chosen = spotList[0];
        float leastCovered = float.MaxValue;

        foreach (var spot in spotList)
        {
            var rect = new Rect2(spot, box.Size).Grow(MARGIN);
            float covered = blocked.Sum(b => b.Intersection(rect).Area);

            // Off-screen parts count as covered
            var onScreen = new Rect2(Vector2.Zero, box.GetViewportRect().Size);
            var bare = new Rect2(spot, box.Size);
            covered += bare.Area - onScreen.Intersection(bare).Area;
            if (covered <= 0)
            {
                chosen = spot;
                break;
            }

            if (covered < leastCovered)
            {
                leastCovered = covered;
                chosen = spot;
            }
        }

        if (box.Position != chosen)
            box.Position = chosen;
    }

    // The movement box is a child of a holder node; the holder's name is the tutorial's name
    private static string BoxName(Node dialog)
    {
        var parent = dialog.GetParent();
        return parent != null && parent.SceneFilePath != MICROBE_TUTORIAL_SCENE ? parent.Name : dialog.Name;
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

    private static void Restore(Control dialog)
    {
        dialog.Scale = Vector2.One;
        dialog.Modulate = new Color(dialog.Modulate, 1);
    }

    /// <summary>One screen spot that draws a single box at a time.</summary>
    private sealed class Lane
    {
        private readonly Dictionary<Control, int> priority = new();
        private readonly Dictionary<Control, long> openedAt = new();
        private readonly HashSet<Control> suppressed = new();
        private long openCounter;

        /// <summary>The box this lane is drawing, if any.</summary>
        public Control? Top { get; private set; }

        public void Add(Control dialog, int boxPriority)
        {
            priority[dialog] = boxPriority;
        }

        public bool Has(Control dialog) => priority.ContainsKey(dialog);

        public void Update()
        {
            foreach (var gone in priority.Keys.Where(d => !GodotObject.IsInstanceValid(d)).ToList())
            {
                priority.Remove(gone);
                openedAt.Remove(gone);
                suppressed.Remove(gone);
            }

            foreach (var dialog in priority.Keys)
            {
                bool visible = dialog.IsInsideTree() && dialog.IsVisibleInTree();

                if (visible && !openedAt.ContainsKey(dialog))
                {
                    openedAt[dialog] = ++openCounter;
                }
                else if (!visible && openedAt.Remove(dialog))
                {
                    if (suppressed.Remove(dialog))
                        Restore(dialog);
                }
            }

            Top = openedAt.Keys.OrderByDescending(d => priority[d]).ThenByDescending(d => openedAt[d])
                .FirstOrDefault();

            foreach (var dialog in openedAt.Keys)
            {
                if (dialog == Top)
                {
                    if (suppressed.Remove(dialog))
                        Restore(dialog);
                }
                else
                {
                    suppressed.Add(dialog);
                    dialog.Scale = Vector2.Zero;
                    dialog.Modulate = new Color(dialog.Modulate, 0);
                }
            }
        }
    }
}
