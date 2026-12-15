// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Arch.Core;
using Arch.Core.Extensions;
using Components;
using Godot;

/// <summary>
///   Pass 2 help for the first five minutes, so a new player doesn't starve before learning the game:
///   <list type="bullet">
///     <item>
///       Starter sugar: until the species' first evolution (generation 1), every time the player cell spawns a
///       cloud of glucose is placed next to it. Thrive's own "free glucose cloud" difficulty option already does
///       this after each editor visit; this extends it to the very first spawn and respawns. Off when that option is
///       off (Hard).
///     </item>
///     <item>
///       Starving guide: while stored sugar is below 30% (or ATP below a quarter), a guide line points to the nearest glucose. Hidden while the
///       tutorial's own guide line is showing.
///     </item>
///   </list>
/// </summary>
public static class StarterHelp
{
    private const float STARVING = 0.25f;

    // Stored sugar below this share of capacity: ATP stays high until sugar is gone, then crashes in ~15 s, so
    // waiting for low ATP is too late to reach food
    private const float LOW_SUGAR = 0.3f;
    private const float SUGAR_AMOUNT = 200000;
    private const float SEARCH_INTERVAL = 0.5f;
    private const double POISON_SHOW_SECONDS = 4;

    // Same offset Thrive uses for its free cloud after the editor
    private static readonly Vector3 SugarOffset = new(0, 0, -25);

    private static MicrobeStage? stage;
    private static GuidanceLine? line;
    private static Entity lastPlayer;
    private static bool seenAnyPlayer;
    private static double sinceSearch;
    private static double sinceProbe;
    private static double poisonedFor;
    private static float lastHealth = -1;
    private static Vector3? target;

    /// <summary>True while the starving guide is pointing at food.</summary>
    public static bool Guiding => line != null && GodotObject.IsInstanceValid(line) && line.Visible;

    /// <summary>
    ///   True for a few seconds after the player loses health while holding hydrogen sulfide (Thrive hurts cells
    ///   without chemosynthesis proteins that store it; new players at the vent don't know why they're dying).
    /// </summary>
    public static bool Poisoned => poisonedFor > 0;

    /// <summary>How many starter sugar clouds were placed this session, for tests.</summary>
    public static int SugarClouds { get; private set; }

    /// <summary>MITOMA_STARTER_HELP=0 turns both helpers off, for before/after measurements.</summary>
    public static bool Enabled { get; } = OS.GetEnvironment("MITOMA_STARTER_HELP") != "0";

    public static void OnStageAdded(MicrobeStage microbeStage)
    {
        stage = microbeStage;
        seenAnyPlayer = false;
        lastPlayer = Entity.Null;

        microbeStage.Ready += () =>
        {
            line = GD.Load<PackedScene>("res://src/engine/GuidanceLine.tscn").Instantiate<GuidanceLine>();
            line.Name = "MitomaStarvingGuide";
            line.Visible = false;
            microbeStage.AddChild(line);
        };
    }

    /// <summary>Called every frame.</summary>
    public static void Update(double delta)
    {
        if (stage == null || !GodotObject.IsInstanceValid(stage) || !stage.IsInsideTree() || line == null ||
            !GodotObject.IsInstanceValid(line))
        {
            return;
        }

        stage.SetMeta("mitoma_player_alive", stage.HasAlivePlayer);
        ShareSpecimen.RunTestOnce(stage);
        Heritage.RunTestOnce(stage);

        if (!stage.HasAlivePlayer || stage.MovingToEditor)
        {
            poisonedFor = 0;
            lastHealth = -1;
            line.Visible = false;
            return;
        }

        var player = stage.Player;

        // For the survival test bot: where the player is and the nearest sugar
        if (player.Has<WorldPosition>())
        {
            var position = player.Get<WorldPosition>().Position;
            stage.SetMeta("mitoma_player_pos", position);
            if (player.Has<CompoundStorage>())
            {
                var bag = player.Get<CompoundStorage>().Compounds;
                float cap = bag.GetCapacityForCompound(Compound.ATP);
                stage.SetMeta("mitoma_atp", cap > 0 ? bag.GetCompoundAmount(Compound.ATP) / cap : 0f);
                stage.SetMeta("mitoma_glucose", bag.GetCompoundAmount(Compound.Glucose));
                stage.SetMeta("mitoma_h2s", bag.GetCompoundAmount(Compound.Hydrogensulfide));
            }

            if (player.Has<Health>())
                stage.SetMeta("mitoma_hp", player.Get<Health>().CurrentHealth);
            sinceProbe += delta;
            if (sinceProbe >= SEARCH_INTERVAL)
            {
                sinceProbe = 0;
                var food = stage.Clouds.FindCompoundNearPoint(position, Compound.Glucose);
                stage.SetMeta("mitoma_food_pos", food ?? position);
                stage.SetMeta("mitoma_food_known", food != null);
            }
        }

        UpdatePoison(player, delta);
        stage.SetMeta("mitoma_poisoned", Poisoned);

        if (!Enabled)
            return;

        if (player != lastPlayer)
        {
            OnPlayerSpawned(player);
            lastPlayer = player;
        }

        UpdateGuide(player, delta);
    }

    private static void UpdatePoison(Entity player, double delta)
    {
        poisonedFor = Mathf.Max(0, poisonedFor - delta);
        if (!player.Has<Health>() || !player.Has<CompoundStorage>())
            return;

        float health = player.Get<Health>().CurrentHealth;
        bool holdingSulfide = player.Get<CompoundStorage>().Compounds.GetCompoundAmount(Compound.Hydrogensulfide) >
            0.005f;
        bool protectedCell = player.Has<OrganelleContainer>() &&
            player.Get<OrganelleContainer>().HydrogenSulfideProtection;

        if (lastHealth >= 0 && health < lastHealth - 0.5f && holdingSulfide && !protectedCell)
            poisonedFor = POISON_SHOW_SECONDS;

        lastHealth = health;
    }

    private static void OnPlayerSpawned(Entity player)
    {
        // A game loaded from a save already has its player; that isn't a spawn
        bool firstSeen = !seenAnyPlayer;
        seenAnyPlayer = true;
        if (firstSeen && stage!.IsLoadedFromSave)
            return;

        var world = stage!.GameWorld;
        if (!world.WorldSettings.FreeGlucoseCloud || world.PlayerSpecies.Generation > 1)
            return;

        if (!player.Has<WorldPosition>())
            return;

        stage.Clouds.AddCloud(Compound.Glucose, SUGAR_AMOUNT, player.Get<WorldPosition>().Position + SugarOffset);
        SugarClouds++;
        GD.Print("MITOMA starter sugar placed (generation 1 spawn)");
    }

    private static void UpdateGuide(Entity player, double delta)
    {
        if (!player.Has<CompoundStorage>() || !player.Has<WorldPosition>())
        {
            line!.Visible = false;
            return;
        }

        var compounds = player.Get<CompoundStorage>().Compounds;
        float capacity = compounds.GetCapacityForCompound(Compound.ATP);
        float sugarCapacity = compounds.GetCapacityForCompound(Compound.Glucose);
        bool starving = (capacity > 0 && compounds.GetCompoundAmount(Compound.ATP) / capacity < STARVING) ||
            (sugarCapacity > 0 && compounds.GetCompoundAmount(Compound.Glucose) / sugarCapacity < LOW_SUGAR);

        // The tutorial's own line already points somewhere useful; don't draw a second one
        if (!starving || HudLooks.OtherGuideLineShowing(line!))
        {
            line!.Visible = false;
            target = null;
            return;
        }

        var position = player.Get<WorldPosition>().Position;

        sinceSearch += delta;
        if (sinceSearch >= SEARCH_INTERVAL || target == null)
        {
            sinceSearch = 0;
            target = stage!.Clouds.FindCompoundNearPoint(position, Compound.Glucose);
        }

        if (target == null)
        {
            line!.Visible = false;
            return;
        }

        line!.Visible = true;
        line.LineStart = position;
        line.SetLineEnd(target.Value);
    }
}
