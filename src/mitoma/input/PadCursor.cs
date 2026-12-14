// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System;
using Godot;

/// <summary>
///   Lets a controller drive the real mouse pointer in the editors: the left stick moves it and A clicks.
///   Thrive's editors place parts where the mouse points, so this makes them usable without a mouse while
///   leaving Thrive's code untouched.
/// </summary>
/// <remarks>
///   <para>
///     Based on "Godot Gamepad Mouse" by mbMayer (MIT License,
///     https://github.com/mbMayer/Godot-Gamepad-Mouse), rewritten in C# for MITOMA.
///   </para>
///   <para>
///     The cursor wakes when the left stick moves in an editor and sleeps when the real mouse or keyboard is
///     used, the D-pad is pressed (menu focus navigation) or the pause menu is open. Only while awake does A
///     become a left click; asleep, A behaves exactly as Thrive defines it. This node must load after
///     InputManager so its _Input runs first and can stop A reaching Thrive's bindings twice.
///   </para>
/// </remarks>
public partial class PadCursor : Node
{
    /// <summary>
    ///   Pointer speed at full stick tilt, in screen heights per second.
    /// </summary>
    private const float FULL_SPEED = 0.9f;

    /// <summary>
    ///   Speed multiplier when the pointer is over the hex grid instead of a GUI control, for precise placing.
    /// </summary>
    private const float GRID_SPEED_FACTOR = 0.5f;

    private const float STICK_DEADZONE = 0.2f;

    /// <summary>
    ///   A real mouse motion this many pixels away from where we last warped the pointer puts the cursor to sleep.
    /// </summary>
    private const float REAL_MOUSE_TOLERANCE = 3.0f;

    private static PadCursor? instance;

    private Vector2 lastWarpTarget = new(float.NaN, float.NaN);
    private Vector2 subPixel;
    private bool clickHeld;

    public static PadCursor? Instance => instance;

    /// <summary>
    ///   True while the stick owns the pointer and A acts as a mouse click.
    /// </summary>
    public bool Awake { get; private set; }

    public override void _Ready()
    {
        instance = this;
        ProcessMode = ProcessModeEnum.Always;

        // Old saved controls would hide the controller map; this autoload is the earliest MITOMA hook to fix that
        MitomaPadDefaults.Apply();
    }

    public override void _ExitTree()
    {
        if (instance == this)
            instance = null;
    }

    public override void _Process(double delta)
    {
        if (!InEditor() || PauseMenuOpen())
        {
            Sleep();
            return;
        }

        var stick = ReadLeftStick();
        if (stick == Vector2.Zero)
        {
            subPixel = Vector2.Zero;
            return;
        }

        Awake = true;

        var viewport = GetViewport();
        var screenHeight = viewport.GetVisibleRect().Size.Y;

        float speed = FULL_SPEED * screenHeight;
        if (viewport.GuiGetHoveredControl() == null)
            speed *= GRID_SPEED_FACTOR;

        // Keep sub-pixel leftovers so slow tilts still creep smoothly
        var move = stick * speed * (float)delta + subPixel;
        var whole = new Vector2(MathF.Truncate(move.X), MathF.Truncate(move.Y));
        subPixel = move - whole;

        if (whole == Vector2.Zero)
            return;

        var size = viewport.GetVisibleRect().Size;
        var target = (viewport.GetMousePosition() + whole).Clamp(Vector2.Zero, size - Vector2.One);

        lastWarpTarget = target;
        viewport.WarpMouse(target);
    }

    public override void _Input(InputEvent @event)
    {
        switch (@event)
        {
            case InputEventMouseMotion motion:
                if (Awake && !float.IsNaN(lastWarpTarget.X) &&
                    motion.Position.DistanceTo(lastWarpTarget) > REAL_MOUSE_TOLERANCE)
                {
                    Sleep();
                }

                break;

            case InputEventKey:
                Sleep();
                break;

            case InputEventJoypadButton button when IsDPad(button.ButtonIndex) && button.Pressed:
                Sleep();
                break;

            case InputEventJoypadButton button when button.ButtonIndex == JoyButton.A && button.Device >= 0:
                // Release must follow a press we turned into a click, even if the cursor fell asleep in between
                if (!Awake && !(clickHeld && !button.Pressed))
                    return;

                SendClick(button.Pressed);
                GetViewport().SetInputAsHandled();
                break;
        }
    }

    private static bool IsDPad(JoyButton button)
    {
        return button is JoyButton.DpadUp or JoyButton.DpadDown or JoyButton.DpadLeft or JoyButton.DpadRight;
    }

    private static Vector2 ReadLeftStick()
    {
        var pads = Input.GetConnectedJoypads();

        // Device 0 is always checked so injected test events work with no pad plugged in
        if (!pads.Contains(0))
            pads.Add(0);

        foreach (var device in pads)
        {
            var stick = new Vector2(Input.GetJoyAxis(device, JoyAxis.LeftX), Input.GetJoyAxis(device, JoyAxis.LeftY));
            var length = stick.Length();
            if (length < STICK_DEADZONE)
                continue;

            // Rescale past the deadzone and square it: fine control near the center, full speed at the rim
            var scaled = Mathf.Min((length - STICK_DEADZONE) / (1 - STICK_DEADZONE), 1.0f);
            return stick / length * scaled * scaled;
        }

        return Vector2.Zero;
    }

    private static bool PauseMenuOpen()
    {
        try
        {
            return PauseMenu.Instance.Visible;
        }
        catch (InstanceNotLoadedYetException)
        {
            return false;
        }
    }

    private bool InEditor()
    {
        return GetTree().CurrentScene is IEditor;
    }

    private void Sleep()
    {
        Awake = false;
        subPixel = Vector2.Zero;
        lastWarpTarget = new Vector2(float.NaN, float.NaN);
    }

    private void SendClick(bool pressed)
    {
        clickHeld = pressed;

        // Injected events are in window pixels; the root viewport is scaled (canvas_items stretch)
        var viewport = GetViewport();
        var position = viewport.GetFinalTransform() * viewport.GetMousePosition();
        var click = new InputEventMouseButton
        {
            ButtonIndex = MouseButton.Left,
            Pressed = pressed,
            Position = position,
            GlobalPosition = position,
            ButtonMask = pressed ? MouseButtonMask.Left : 0,
        };

        Input.ParseInputEvent(click);

        // A clicked button keeps GUI focus, which would turn the D-pad (zoom, undo/redo) into menu navigation.
        // The pointer is the way around while the cursor is in use, so let go of focus after each click.
        if (!pressed)
            Callable.From(() => viewport.GuiReleaseFocus()).CallDeferred();
    }
}
