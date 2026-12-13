// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Godot;

/// <summary>
///   MITOMA's death burst: a blood cloud (this node) with torn-tissue and
///   droplet layers as children. Thrive's CellBurstEffectSystem only sizes the
///   root particle system, so this copies the dead cell's size onto the
///   child layers and then starts them. With gore turned off it draws
///   Thrive's original pale sparkle burst instead.
/// </summary>
public partial class CellBurstGore : GpuParticles3D
{
    // Scene default for the root's emission radius; Thrive overwrites it with
    // half the dead cell's radius right after spawning.
    private const float UNSET_RADIUS = 0.001f;

    // Frames to wait for Thrive's system before falling back to a default.
    private const int MAX_WAIT_FRAMES = 4;

    private int waitedFrames;
    private bool started;

    [Export]
    public Mesh? CleanDrawPass { get; set; }

    [Export]
    public Material? CleanProcessMaterial { get; set; }

    public override void _Ready()
    {
        if (!MitomaSettings.Instance.Gore)
        {
            if (CleanDrawPass != null)
                DrawPass1 = CleanDrawPass;
            if (CleanProcessMaterial != null)
                ProcessMaterial = (Material)CleanProcessMaterial.Duplicate();

            Amount = 300;
            foreach (var child in GetChildren())
            {
                if (child is GpuParticles3D layer)
                    layer.Visible = false;
            }

            started = true;
        }
    }

    public override void _Process(double delta)
    {
        if (started)
        {
            SetProcess(false);
            return;
        }

        var radius = ((ParticleProcessMaterial)ProcessMaterial).EmissionSphereRadius * 2;
        if (radius <= UNSET_RADIUS * 2 && ++waitedFrames < MAX_WAIT_FRAMES)
            return;

        if (radius <= UNSET_RADIUS * 2)
            radius = 2;

        StartLayers(radius);
        started = true;
        SetProcess(false);
    }

    private void StartLayers(float radius)
    {
        // The cloud itself: puffs grow with the cell. Edit a fresh copy and
        // assign it, or the change reaches the GPU after the burst is emitted.
        var root = (ParticleProcessMaterial)ProcessMaterial.Duplicate();
        root.ScaleMin = radius * 0.9f;
        root.ScaleMax = radius * 1.4f;
        root.InitialVelocityMin = radius * 0.25f;
        root.InitialVelocityMax = radius * 0.6f;

        // Thrive pushes its sparkles outward the whole time; a blood cloud
        // should bloom and then hang in the water.
        root.LinearAccelMin = 0;
        root.LinearAccelMax = 0;
        root.DampingMin = radius * 0.08f;
        root.DampingMax = radius * 0.15f;
        ProcessMaterial = root;
        Restart();

        foreach (var child in GetChildren())
        {
            if (child is not GpuParticles3D layer)
                continue;

            // Each burst gets its own copy so simultaneous deaths don't share sizes.
            var material = (ParticleProcessMaterial)layer.ProcessMaterial.Duplicate();
            material.EmissionSphereRadius = radius * 0.5f;
            material.InitialVelocityMin *= radius;
            material.InitialVelocityMax *= radius;
            material.ScaleMin *= radius;
            material.ScaleMax *= radius;
            layer.ProcessMaterial = material;
            layer.Restart();
        }
    }
}
