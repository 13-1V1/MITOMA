// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>
///   Pass 2 "your history shapes the creature", first step. When the player's species becomes multicellular, the
///   play history Thrive already saves with the game (<see cref="WorldStatsTracker"/>: cells engulfed and digested,
///   deaths, damage by type, where you reproduced) is read into a lineage:
///   <list type="bullet">
///     <item>Hunter — digested 10+ cells or engulfed 20+.</item>
///     <item>Vent-born — reproduced mostly in volcanic vents.</item>
///     <item>Survivor — died 5+ times.</item>
///     <item>Grazer — none of the above.</item>
///   </list>
///   The lineage unlocks one matching part early (through Thrive's own unlock system, so it is saved with the game)
///   and a Lineage Record window says so when the editor opens. Player species only; AI species are untouched.
/// </summary>
public static class Heritage
{
    private const int HUNTER_DIGESTED = 10;
    private const int HUNTER_ENGULFED = 20;
    private const int SURVIVOR_DEATHS = 5;
    private const double CLEAR_SECONDS = 2.5;
    private const int TEST_DELAY_FRAMES = 600;

    // Most advanced first: the first one not already unlocked is the heritage part
    private static readonly Dictionary<Lineage, string[]> HeritageParts = new()
    {
        { Lineage.Hunter, new[] { "oxytoxy", "lysosome", "pilus" } },
        { Lineage.VentBorn, new[] { "thermoplast", "ferroplast", "thermosynthase" } },
        { Lineage.Survivor, new[] { "melanosome", "pilus", "oxytoxyProteins" } },
        { Lineage.Grazer, new[] { "axon", "flagellum", "actomyosin" } },
    };

    private static readonly HashSet<Control> Tutorials = new();

    private static Record? pending;
    private static bool testDone;
    private static int testFrames;
    private static Node? waitingEditor;
    private static double clearFor;

    public enum Lineage
    {
        Hunter,
        VentBorn,
        Survivor,
        Grazer,
    }

    /// <summary>The last record made, for tests.</summary>
    public static Record? Last { get; private set; }

    /// <summary>
    ///   Test hook (MITOMA_TEST_HERITAGE=1 only): pretends the player digested 12 cells and became multicellular,
    ///   then shows the Lineage Record over the stage, for tests/mitoma screenshots.
    /// </summary>
    public static void RunTestOnce(MicrobeStage stage)
    {
        if (testDone || OS.GetEnvironment("MITOMA_TEST_HERITAGE") != "1" || !stage.HasAlivePlayer ||
            stage.CurrentGame == null)
        {
            return;
        }

        // Fire like a real stage change would: after the opening boxes, not on the first frame
        if (++testFrames < TEST_DELAY_FRAMES)
            return;

        testDone = true;
        stage.CurrentGame.GameWorld.StatisticsTracker.TotalDigestedByPlayer.Increment(12);
        OnBecameMulticellular(stage.CurrentGame);
        OnEditorReady(stage);
    }

    /// <summary>Called from MicrobeStage right after the species becomes multicellular.</summary>
    public static void OnBecameMulticellular(GameProperties game)
    {
        try
        {
            var record = Read(game);
            record.UnlockedPart = UnlockHeritagePart(game, record.Lineage);
            pending = record;
            Last = record;
            GD.Print("MITOMA heritage: ", record.Lineage, " digested=", record.Digested, " engulfed=",
                record.Engulfed, " deaths=", record.Deaths, " home=", record.HomeBiome, " unlocked=",
                record.UnlockedPart ?? "none");
        }
        catch (System.Exception e)
        {
            // Never block the stage change over flavour
            GD.PrintErr("MITOMA heritage failed: ", e.Message);
        }
    }

    /// <summary>Queues the Lineage Record for the editor that just opened; it shows once no tutorial box is up.</summary>
    public static void OnEditorReady(Node editor)
    {
        if (pending != null)
        {
            waitingEditor = editor;
            clearFor = 0;
        }
    }

    public static void OnTutorialDialogAdded(Control dialog)
    {
        Tutorials.Add(dialog);
    }

    /// <summary>Called every frame.</summary>
    public static void Update(double delta)
    {
        if (waitingEditor == null)
            return;

        if (!GodotObject.IsInstanceValid(waitingEditor) || !waitingEditor.IsInsideTree())
            return;

        Tutorials.RemoveWhere(d => !GodotObject.IsInstanceValid(d));

        foreach (var box in Tutorials)
        {
            // Tutorial boxes are hidden by look as well as by Visible
            if (box.IsInsideTree() && box.IsVisibleInTree() && box.Scale.X > 0.5f && box.Modulate.A > 0.1f)
            {
                clearFor = 0;
                return;
            }
        }

        // Boxes pop up a moment after a scene loads: wait for a calm 2.5 s first
        // (counted only while the game runs: loading pauses the tree before any box exists)
        if (!waitingEditor.GetTree().Paused)
            clearFor += delta;

        if (clearFor < CLEAR_SECONDS)
            return;

        var editor = waitingEditor;
        waitingEditor = null;
        Show(editor);
    }

    public static Record Read(GameProperties game)
    {
        var stats = game.GameWorld.StatisticsTracker;
        var record = new Record
        {
            Engulfed = stats.TotalEngulfedByPlayer.Value,
            Digested = stats.TotalDigestedByPlayer.Value,
            Deaths = stats.TotalPlayerDeaths.Value,
            Splits = stats.PlayerReproductionStatistic.TimesReproduced,
        };

        var home = stats.PlayerReproductionStatistic.ReproducedInBiomes.OrderByDescending(b => b.Value)
            .FirstOrDefault();
        record.HomeBiome = home.Key?.Name ?? string.Empty;
        bool ventHome = home.Key?.InternalName.Contains("vent") == true;

        var damage = stats.PlayerReceivedDamage.DamageByType;
        if (damage.Count > 0)
            record.WorstDamage = damage.OrderByDescending(d => d.Value).First().Key;

        if (record.Digested >= HUNTER_DIGESTED || record.Engulfed >= HUNTER_ENGULFED)
        {
            record.Lineage = Lineage.Hunter;
        }
        else if (ventHome)
        {
            record.Lineage = Lineage.VentBorn;
        }
        else if (record.Deaths >= SURVIVOR_DEATHS)
        {
            record.Lineage = Lineage.Survivor;
        }
        else
        {
            record.Lineage = Lineage.Grazer;
        }

        return record;
    }

    public static string Describe(Record record)
    {
        var lines = new List<string>
        {
            Localization.Translate("MITOMA_LINEAGE_" + record.Lineage.ToString().ToUpperInvariant()),
            string.Empty,
            Localization.Translate("MITOMA_LINEAGE_STATS").FormatSafe(record.Splits, record.Digested,
                record.Deaths),
        };

        if (!string.IsNullOrEmpty(record.HomeBiome))
            lines.Add(Localization.Translate("MITOMA_LINEAGE_HOME").FormatSafe(record.HomeBiome));

        if (record.UnlockedPart != null)
        {
            var part = SimulationParameters.Instance.GetOrganelleType(record.UnlockedPart);
            lines.Add(string.Empty);
            lines.Add(Localization.Translate("MITOMA_LINEAGE_UNLOCK").FormatSafe(part.Name));
        }

        return string.Join("\n", lines);
    }

    private static void Show(Node editor)
    {
        if (pending == null)
            return;

        var record = pending;
        pending = null;

        // Thrive's own dialog, so it looks and navigates (pad focus) like every other window in the game
        var dialog = GD.Load<PackedScene>("res://src/gui_common/dialogs/CustomConfirmationDialog.tscn")
            .Instantiate<CustomConfirmationDialog>();
        dialog.WindowTitle = Localization.Translate("MITOMA_LINEAGE_TITLE");
        dialog.DialogText = Describe(record);
        dialog.HideCancelButton = true;
        dialog.CenterText = false;

        // Own top layer with a full-screen holder: the editor/stage roots aren't Controls, so there's nothing to
        // centre in otherwise, and this keeps it above tutorial boxes
        var layer = new CanvasLayer { Name = "MitomaLineageLayer", Layer = 50 };
        var holder = new Control { MouseFilter = Control.MouseFilterEnum.Ignore };
        holder.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        layer.AddChild(holder);
        holder.AddChild(dialog);
        editor.AddChild(layer);

        dialog.Closed += layer.QueueFree;
        dialog.CustomMinimumSize = new Vector2(560, 0);
        dialog.PopupCenteredShrink();
    }

    private static string? UnlockHeritagePart(GameProperties game, Lineage lineage)
    {
        var simulation = SimulationParameters.Instance;
        foreach (var name in HeritageParts[lineage])
        {
            if (!simulation.DoesOrganelleExist(name))
                continue;

            if (game.GameWorld.UnlockProgress.UnlockOrganelle(simulation.GetOrganelleType(name), game))
                return name;
        }

        return null;
    }

    public class Record
    {
        public Lineage Lineage { get; set; }
        public int Engulfed { get; set; }
        public int Digested { get; set; }
        public int Deaths { get; set; }
        public int Splits { get; set; }
        public string HomeBiome { get; set; } = string.Empty;
        public string WorstDamage { get; set; } = string.Empty;
        public string? UnlockedPart { get; set; }
    }
}
