// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

using System;
using System.Collections.Generic;
using System.IO;
using Godot;
using FileAccess = Godot.FileAccess;

/// <summary>
///   Pass 2 species sharing, built on Thrive's fossil files (a fossilised species is already a single shareable
///   <c>.thrivefossil</c> file in the fossils folder):
///   <list type="bullet">
///     <item>
///       Specimen card: every fossil gets a "&lt;name&gt; card.png" next to it — picture, name and stats in MITOMA's
///       look — made when the fossilise dialog closes and when the Museum opens.
///     </item>
///     <item>Import: an "Import specimen" button on the Museum page copies chosen fossil files in.</item>
///   </list>
/// </summary>
public static class ShareSpecimen
{
    public const string CARD_SUFFIX = " card.png";

    private const int CARD_WIDTH = 900;
    private const int CARD_HEIGHT = 520;

    private static readonly Color Void = new("#090D0C");
    private static readonly Color Line = new("#2F5A52");
    private static readonly Color Bile = new("#C2B85A");
    private static readonly Color Bone = new("#DCD5C6");
    private static readonly Color Dim = new("#8A9A8F");

    private static readonly HashSet<string> Pending = new();
    private static bool testDone;

    /// <summary>Cards made this session, for tests.</summary>
    public static int CardsMade { get; private set; }

    /// <summary>
    ///   Test hook (MITOMA_TEST_SHARE=1 only): fossilises the player species like the pause-menu dialog does, makes its
    ///   card, then imports a copy of the file, so tests/mitoma/ShareSpecimenTest can check all three.
    /// </summary>
    public static void RunTestOnce(MicrobeStage stage)
    {
        if (testDone || OS.GetEnvironment("MITOMA_TEST_SHARE") != "1" || !stage.HasAlivePlayer)
            return;

        testDone = true;
        var species = stage.GameWorld.PlayerSpecies;
        var name = "MitomaShareTest";
        var preview = Image.CreateEmpty(256, 256, false, Image.Format.Rgba8);
        preview.Fill(new Color("#6B4579"));

        var fossil = new FossilisedSpecies(new FossilisedSpeciesInformation(
            FossilisedSpeciesInformation.SpeciesType.Microbe), species, name) { PreviewImage = preview };
        fossil.FossiliseToFile();
        GD.Print("MITOMA test fossil written");

        MakeMissingCards(stage);

        var source = ProjectSettings.GlobalizePath(Path.Combine(Constants.FOSSILISED_SPECIES_FOLDER,
            name + Constants.FOSSIL_EXTENSION_WITH_DOT));
        var outside = Path.Combine(OS.GetUserDataDir(), name + Constants.FOSSIL_EXTENSION_WITH_DOT);
        System.IO.File.Copy(source, outside, true);
        GD.Print("MITOMA test import copied ", ImportFiles(new[] { outside }));
        System.IO.File.Delete(outside);
    }

    public static void OnFossilDialogAdded(Control dialog)
    {
        dialog.VisibilityChanged += () =>
        {
            if (!dialog.Visible)
                MakeMissingCards(dialog);
        };
    }

    public static void OnMuseumPageAdded(Control page)
    {
        page.Ready += () =>
        {
            var folderButton = page.FindChild("FossilFolder", true, false) as Button;
            if (folderButton?.GetParent() is not Container holder)
                return;

            // FossilFolder sits in a CenterContainer; wrap both buttons in a row
            var row = new HBoxContainer { Name = "MitomaShareRow" };
            row.AddThemeConstantOverride("separation", 12);
            holder.RemoveChild(folderButton);
            holder.AddChild(row);
            row.AddChild(folderButton);

            var import = new Button
            {
                Name = "MitomaImportSpecimen",
                Text = Localization.Translate("MITOMA_IMPORT_SPECIMEN"),
                TooltipText = Localization.Translate("MITOMA_IMPORT_SPECIMEN_TOOLTIP"),
                FocusMode = Control.FocusModeEnum.All,
            };
            import.Pressed += () => OpenImportDialog(page);
            row.AddChild(import);
        };

        page.VisibilityChanged += () =>
        {
            if (page.IsVisibleInTree())
                MakeMissingCards(page);
        };
    }

    /// <summary>Copies fossil files into the fossils folder. Returns how many were copied.</summary>
    public static int ImportFiles(IEnumerable<string> paths)
    {
        DirAccess.MakeDirRecursiveAbsolute(Constants.FOSSILISED_SPECIES_FOLDER);
        int copied = 0;

        foreach (var path in paths)
        {
            if (!path.EndsWith(Constants.FOSSIL_EXTENSION_WITH_DOT, StringComparison.OrdinalIgnoreCase))
                continue;

            var name = Path.GetFileName(path);
            var target = Path.Combine(Constants.FOSSILISED_SPECIES_FOLDER, name);

            // Don't overwrite one already in the museum: keep both
            int n = 2;
            while (FileAccess.FileExists(target))
            {
                target = Path.Combine(Constants.FOSSILISED_SPECIES_FOLDER,
                    $"{Path.GetFileNameWithoutExtension(name)} ({n++}){Constants.FOSSIL_EXTENSION_WITH_DOT}");
            }

            if (DirAccess.CopyAbsolute(path, ProjectSettings.GlobalizePath(target)) == Error.Ok)
            {
                copied++;
                GD.Print("MITOMA imported specimen ", target);
            }
            else
            {
                GD.PrintErr("MITOMA failed to import specimen ", path);
            }
        }

        return copied;
    }

    /// <summary>Makes a card for every fossil that doesn't have one yet.</summary>
    public static void MakeMissingCards(Node anyNodeInTree)
    {
        if (!anyNodeInTree.IsInsideTree())
            return;

        foreach (var fossil in FossilisedSpecies.CreateListOfFossils(false))
        {
            var card = CardPath(fossil);
            if (FileAccess.FileExists(card) || !Pending.Add(fossil))
                continue;

            MakeCard(anyNodeInTree.GetTree(), fossil);
        }
    }

    public static string CardPath(string fossilFile)
    {
        return Path.Combine(Constants.FOSSILISED_SPECIES_FOLDER,
            Path.GetFileNameWithoutExtension(fossilFile) + CARD_SUFFIX);
    }

    private static void OpenImportDialog(Control page)
    {
        var dialog = new FileDialog
        {
            Title = Localization.Translate("MITOMA_IMPORT_SPECIMEN"),
            FileMode = FileDialog.FileModeEnum.OpenFiles,
            Access = FileDialog.AccessEnum.Filesystem,
            Filters = new[] { "*" + Constants.FOSSIL_EXTENSION_WITH_DOT + " ; MITOMA specimen" },
            UseNativeDialog = false,
            Size = new Vector2I(900, 600),
        };

        dialog.CurrentDir = OS.GetSystemDir(OS.SystemDir.Downloads);
        dialog.FilesSelected += files =>
        {
            int copied = ImportFiles(files);
            GD.Print("MITOMA imported ", copied, " specimen file(s)");

            // Thrive's page reloads its list when told the Thriveopedia was opened
            if (page is ThriveopediaMuseumPage museum)
                museum.OnThriveopediaOpened();
        };
        dialog.CloseRequested += dialog.QueueFree;
        dialog.Canceled += dialog.QueueFree;
        dialog.Confirmed += dialog.QueueFree;

        page.AddChild(dialog);
        dialog.PopupCentered();
    }

    private static async void MakeCard(SceneTree tree, string fossilFile)
    {
        try
        {
            var fossil = FossilisedSpecies.LoadSpeciesFromFile(fossilFile);
            if (fossil == null)
                return;

            var viewport = new SubViewport
            {
                Size = new Vector2I(CARD_WIDTH, CARD_HEIGHT),
                TransparentBg = false,
                RenderTargetUpdateMode = SubViewport.UpdateMode.Once,
                Disable3D = true,
            };
            viewport.AddChild(BuildCard(fossil));
            tree.Root.AddChild(viewport);

            // Layout settles on one frame, drawing on the next
            await tree.ToSignal(tree, SceneTree.SignalName.ProcessFrame);
            viewport.RenderTargetUpdateMode = SubViewport.UpdateMode.Once;
            await tree.ToSignal(RenderingServer.Singleton, RenderingServerInstance.SignalName.FramePostDraw);

            var image = viewport.GetTexture().GetImage();
            image.SavePng(CardPath(fossilFile));
            viewport.QueueFree();
            CardsMade++;
            GD.Print("MITOMA specimen card saved ", CardPath(fossilFile));
        }
        catch (Exception e)
        {
            GD.PrintErr("MITOMA specimen card failed for ", fossilFile, ": ", e.Message);
        }
        finally
        {
            Pending.Remove(fossilFile);
        }
    }

    private static Control BuildCard(FossilisedSpecies fossil)
    {
        var species = fossil.Species;

        var frame = new PanelContainer { Size = new Vector2(CARD_WIDTH, CARD_HEIGHT) };
        frame.AddThemeStyleboxOverride("panel", new StyleBoxFlat
        {
            BgColor = Void,
            BorderColor = Line,
            BorderWidthLeft = 4,
            BorderWidthRight = 4,
            BorderWidthTop = 4,
            BorderWidthBottom = 4,
            ContentMarginLeft = 32,
            ContentMarginRight = 32,
            ContentMarginTop = 24,
            ContentMarginBottom = 20,
        });

        var column = new VBoxContainer();
        column.AddThemeConstantOverride("separation", 14);
        frame.AddChild(column);

        column.AddChild(MakeLabel("SPECIMEN FILE", "res://assets/fonts/Jura-Variable.ttf", 26, Bile));
        column.AddChild(new HSeparator());

        var body = new HBoxContainer { SizeFlagsVertical = Control.SizeFlags.ExpandFill };
        body.AddThemeConstantOverride("separation", 28);
        column.AddChild(body);

        var picture = new TextureRect
        {
            CustomMinimumSize = new Vector2(360, 360),
            ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
            StretchMode = TextureRect.StretchModeEnum.KeepAspectCentered,
        };
        if (fossil.PreviewImage != null)
            picture.Texture = ImageTexture.CreateFromImage(fossil.PreviewImage);
        body.AddChild(picture);

        var facts = new VBoxContainer { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        facts.AddThemeConstantOverride("separation", 10);
        body.AddChild(facts);

        facts.AddChild(MakeLabel(species.FormattedName, "res://assets/fonts/Lato-BoldItalic.ttf", 34, Bone));
        facts.AddChild(MakeLabel(Fact("Generation", species.Generation.ToString()), null, 22, Bone));
        facts.AddChild(MakeLabel(Fact("Population", species.Population.ToString("N0")), null, 22, Bone));

        switch (species)
        {
            case MicrobeSpecies microbe:
                facts.AddChild(MakeLabel(Fact("Form", "Single cell"), null, 22, Bone));
                facts.AddChild(MakeLabel(Fact("Parts", microbe.Organelles.Count.ToString()), null, 22, Bone));
                facts.AddChild(MakeLabel(Fact("Membrane", microbe.MembraneType.Name), null, 22, Bone));
                break;
            case MulticellularSpecies multicellular:
                facts.AddChild(MakeLabel(Fact("Form", "Colony organism"), null, 22, Bone));
                facts.AddChild(MakeLabel(Fact("Cells", multicellular.GameplayCells.Count.ToString()), null, 22,
                    Bone));
                break;
        }

        facts.AddChild(MakeLabel($"Filed {fossil.Info.CreatedAt:MM/dd/yyyy}", null, 18, Dim));

        column.AddChild(MakeLabel("MITOMA  ·  share the .thrivefossil file next to this card", null, 16, Dim));
        return frame;
    }

    private static string Fact(string name, string value)
    {
        return $"{name}:  {value}";
    }

    private static Label MakeLabel(string text, string? font, int size, Color colour)
    {
        var settings = new LabelSettings
        {
            FontSize = size,
            FontColor = colour,
            Font = GD.Load<Font>(font ?? "res://assets/fonts/Lato-Regular.ttf"),
        };

        return new Label
        {
            Text = text,
            LabelSettings = settings,
            AutowrapMode = TextServer.AutowrapMode.WordSmart,
        };
    }
}
