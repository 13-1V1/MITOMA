// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Arch.Core;
using Arch.Core.Extensions;
using Components;
using Godot;

/// <summary>
///   Pass 2 controller rumble in the microbe stage, read from the player cell each frame (no Thrive code changes):
///   taking damage (scaled by how hard the hit was), swallowing something, being swallowed, and dying.
///   Only pads that were used in the last minute rumble, so a keyboard player with a pad plugged in feels nothing.
/// </summary>
public static class PadRumble
{
    // Slow health loss (starving) shouldn't buzz constantly: only a drop of this share of max health within the
    // window counts as a hit
    private const float HIT_SHARE = 0.04f;
    private const double HIT_WINDOW = 0.25;
    private const double PAD_RECENT = 60;

    private static MicrobeStage? stage;
    private static Entity lastPlayer;
    private static float lastHealth = -1;
    private static float windowDrop;
    private static double windowTime;
    private static int lastEngulfedCount;
    private static bool wasBeingEngulfed;
    private static bool wasAlive;
    private static double sincePadUsed = double.MaxValue;

    /// <summary>Last rumble fired, for tests: name, weak, strong, seconds.</summary>
    public static (string Name, float Weak, float Strong, float Seconds) LastRumble { get; private set; }

    public static int RumbleCount { get; private set; }

    /// <summary>What caused the last damage rumble (Thrive's damage type name, e.g. "hydrogenSulfide").</summary>
    public static string LastDamageSource { get; private set; } = string.Empty;

    public static void OnStageAdded(MicrobeStage microbeStage)
    {
        stage = microbeStage;
        lastPlayer = default;
        lastHealth = -1;
        wasAlive = false;
    }

    /// <summary>Called from HudTidy's input hook for every event.</summary>
    public static void OnInput(InputEvent @event)
    {
        if (@event is InputEventJoypadButton or InputEventJoypadMotion { AxisValue: > 0.3f or < -0.3f })
            sincePadUsed = 0;
    }

    public static void Update(double delta)
    {
        sincePadUsed += delta;

        if (stage == null || !GodotObject.IsInstanceValid(stage) || !stage.IsInsideTree())
            return;

        bool alive = stage.HasAlivePlayer;
        if (wasAlive && !alive)
            Rumble("death", 1.0f, 1.0f, 0.8f);

        wasAlive = alive;
        if (!alive)
        {
            lastHealth = -1;
            return;
        }

        var player = stage.Player;
        if (player != lastPlayer)
        {
            lastPlayer = player;
            lastHealth = -1;
            lastEngulfedCount = 0;
            wasBeingEngulfed = false;
        }

        if (player.Has<Health>())
            CheckDamage(player.Get<Health>(), delta);

        if (player.Has<Engulfer>())
        {
            int count = player.Get<Engulfer>().EngulfedObjects?.Count ?? 0;
            if (count > lastEngulfedCount)
                Rumble("engulf", 0.45f, 0.0f, 0.12f);

            lastEngulfedCount = count;
        }

        if (player.Has<Engulfable>())
        {
            bool beingEngulfed = player.Get<Engulfable>().HostileEngulfer.IsAliveAndNotNull();
            if (beingEngulfed && !wasBeingEngulfed)
                Rumble("engulfed", 0.6f, 0.8f, 0.5f);

            wasBeingEngulfed = beingEngulfed;
        }
    }

    private static void CheckDamage(Health health, double delta)
    {
        float current = health.CurrentHealth;
        if (lastHealth >= 0 && current < lastHealth)
            windowDrop += lastHealth - current;

        lastHealth = current;
        windowTime += delta;

        if (health.MaxHealth > 0 && windowDrop >= health.MaxHealth * HIT_SHARE)
        {
            float strength = Mathf.Clamp(windowDrop / health.MaxHealth * 3, 0.25f, 1.0f);
            var recent = health.RecentDamageReceived;
            LastDamageSource = recent is { Count: > 0 } ? recent[^1].DamageSource : string.Empty;
            Rumble("damage", strength, strength * 0.7f, 0.18f);
            windowDrop = 0;
            windowTime = 0;
        }

        if (windowTime >= HIT_WINDOW)
        {
            windowDrop = 0;
            windowTime = 0;
        }
    }

    private static void Rumble(string name, float weak, float strong, float seconds)
    {
        LastRumble = (name, weak, strong, seconds);
        RumbleCount++;

        if (sincePadUsed > PAD_RECENT)
            return;

        foreach (var device in Input.GetConnectedJoypads())
            Input.StartJoyVibration(device, weak, strong, seconds);
    }
}
