# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# M5: points Thrive's multicellular / editor / Macroscopic scenes at MITOMA's
# pieces. Safe to re-run; re-run after an upstream merge if Thrive's version
# of a file wins a conflict.   python tools/mitoma/apply_multicellular.py
#
# - EditorArrow.tscn: bile-green arrow (both editors)
# - IntercellularConnection.tscn: MITOMA sinew shader (shaders/mitoma/
#   Sinew.gdshader) + membrane tissue detail. Thrive's uid is dropped from
#   the swapped line: Godot trusts a uid over its path.
# - MacroscopicStage.tscn: add the MITOMA post-process filter
# Texture art: tools/mitoma/make_editor_hexes.py.
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
NL = "\r\n"

# (file, exact Thrive text, MITOMA text). "\n" is turned into the file's
# own line ending.
EDITS = [
    ("assets/models/EditorArrow.tscn",
     '[ext_resource type="ArrayMesh" uid="uid://uqcoxfddple5" path="res://assets/models/EditorArrow.mesh" id="1"]\n',
     '[ext_resource type="ArrayMesh" uid="uid://uqcoxfddple5" path="res://assets/models/EditorArrow.mesh" id="1"]\n'
     '[ext_resource type="Material" path="res://assets/mitoma/materials/EditorArrow_0.tres" id="mitoma_arrow0"]\n'
     '[ext_resource type="Material" path="res://assets/mitoma/materials/EditorArrow_1.tres" id="mitoma_arrow1"]\n'),
    ("assets/models/EditorArrow.tscn",
     'mesh = ExtResource("1")\n',
     'mesh = ExtResource("1")\n'
     'surface_material_override/0 = ExtResource("mitoma_arrow0")\n'
     'surface_material_override/1 = ExtResource("mitoma_arrow1")\n'),
    ("src/multicellular_stage/IntercellularConnection.tscn",
     '[ext_resource type="Shader" uid="uid://ds2t62ln8y85p" path="res://shaders/IntercellularConnection.gdshader" id="1_ohjgk"]\n',
     '[ext_resource type="Shader" path="res://shaders/mitoma/Sinew.gdshader" id="1_ohjgk"]\n'
     '[ext_resource type="Texture2D" path="res://assets/mitoma/textures/membranes/SingleMembrane.png" id="mitoma_tissue"]\n'
     '[ext_resource type="Texture2D" path="res://assets/mitoma/textures/membranes/SingleMembrane_normal.png" id="mitoma_tissue_n"]\n'),
    ("src/multicellular_stage/IntercellularConnection.tscn",
     'shader_parameter/tint = Vector3(1, 1, 1)\n',
     'shader_parameter/tint = Vector3(1, 1, 1)\n'
     'shader_parameter/tissueTexture = ExtResource("mitoma_tissue")\n'
     'shader_parameter/tissueNormal = ExtResource("mitoma_tissue_n")\n'),
    ("src/macroscopic_stage/MacroscopicStage.tscn",
     'path="res://src/macroscopic_stage/ProgressBarSystem.tscn" id="12"]\n',
     'path="res://src/macroscopic_stage/ProgressBarSystem.tscn" id="12"]\n'
     '[ext_resource type="PackedScene" path="res://src/mitoma/MitomaPostFX.tscn" id="mitoma_post"]\n'),
    ("src/macroscopic_stage/MacroscopicStage.tscn",
     '\n[node name="MacroscopicHUD" parent="."',
     '\n[node name="MitomaPostFX" parent="." instance=ExtResource("mitoma_post")]\n'
     '\n[node name="MacroscopicHUD" parent="."'),
]


def main():
    for rel, old, new in EDITS:
        path = ROOT / rel
        raw = path.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        nl = NL if "\r\n" in text else "\n"
        old, new = old.replace("\n", nl), new.replace("\n", nl)
        if new in text:
            print(f"{rel}: already applied")
            continue
        if text.count(old) != 1:
            sys.exit(f"{rel}: expected Thrive text not found once; check by hand")
        text = text.replace(old, new)
        path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
        print(f"{rel}: applied")


if __name__ == "__main__":
    main()
