// Created by: Brennan Meyer with use of Claude Code 12/12/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using Godot;

/// <summary>
///   MITOMA branding switches in one place, so the edits inside Thrive's own files stay one line each and are easy
///   to carry across upstream merges.
/// </summary>
public static class MitomaBrand
{
    public const string GAME_NAME = "MITOMA";

    /// <summary>
    ///   Where the player can get this game's source code (GPLv3 requires this to be offered)
    /// </summary>
    public const string SOURCE_CODE_URL = "https://github.com/13-1V1/MITOMA";

    /// <summary>
    ///   Thrive's news feed is downloaded from Revolutionary Games' servers. MITOMA never contacts them.
    /// </summary>
    public const bool THRIVE_NEWS_FEED_ALLOWED = false;

    /// <summary>
    ///   Size of button pictures inside text (tutorials). Thrive uses 30; the pad shoulder pictures only fill half
    ///   their image, so at 30 LB/RB read as tiny.
    /// </summary>
    public const int INPUT_GLYPH_SIZE = 42;

    /// <summary>
    ///   Gallery the loading screen picks its picture from. "MitomaArt" is MITOMA's own art, written into
    ///   gallery.json by tools/mitoma/install_loading_art.py. Set to "ConceptArt" for Thrive's.
    /// </summary>
    public const string LOADING_GALLERY = "MitomaArt";

    /// <summary>The player's first species (Thrive's is "Primum thrivium").</summary>
    public const string STARTING_GENUS = "Primum";

    public const string STARTING_EPITHET = "mitomae";

    /// <summary>
    ///   The startup video shows the Thrive and Revolutionary Games logos. Off until MITOMA has its own.
    /// </summary>
    public const bool THRIVE_INTRO_VIDEO_ALLOWED = false;

    /// <summary>
    ///   Links to Thrive's social media, forums, bug tracker and translation site. Hidden so MITOMA players don't
    ///   send their feedback to the Thrive team.
    /// </summary>
    public const bool SHOW_THRIVE_COMMUNITY_LINKS = false;

    /// <summary>
    ///   Hides nodes by path under the given root. Missing paths are reported instead of crashing so that an
    ///   upstream scene rename doesn't break startup.
    /// </summary>
    public static void HideNodes(Node root, params string[] paths)
    {
        foreach (var path in paths)
        {
            if (root.GetNodeOrNull(path) is CanvasItem item)
            {
                item.Visible = false;
            }
            else
            {
                GD.PrintErr("MitomaBrand: node to hide not found: ", path);
            }
        }
    }
}
