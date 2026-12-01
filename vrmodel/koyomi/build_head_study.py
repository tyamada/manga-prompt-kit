"""Build Koyomi's v02-alpha02 head study from the existing v02 rig."""

import argparse
import math
from pathlib import Path

import build_v02 as previous
import build_vrm as base

VERSION = "v02-alpha02"
ROOT = Path(__file__).resolve().parent

# Lit color, shade color, shading shift and the softness of the light transition.
HEAD_MATERIALS = {
    "skin": ("#ffd6bf", "#e6a48b", .20, .72),
    "ear": ("#f8bca4", "#d78e77", .20, .72),
    "blush": ("#f6aa9c", "#ec9b8b", .28, .67),
    "hair": ("#af5439", "#743725", .04, .84),
    "hair light": ("#bc6448", "#854432", .04, .84),
    "hair shade": ("#944831", "#632e23", .04, .84),
    "hair sheen": ("#de8c6e", "#ae5a43", .12, .78),
    "clip": ("#f78680", "#c85151", .12, .82),
    "clip edge": ("#88382f", "#6e3029", .09, .82),
    "eye white": ("#fff7ee", "#f0dfdd", .32, .68),
    "iris": ("#9c5535", "#63331f", .23, .76),
    "iris edge": ("#4d261b", "#351c17", .25, .76),
    "iris light": ("#c98155", "#aa5935", .24, .76),
    "ink": ("#34221e", "#2a1c19", .28, .74),
    "glint": ("#fffdf7", "#fffaf1", .38, .66),
    "brow": ("#794232", "#593027", .24, .76),
    "mouth": ("#6a3431", "#4e2423", .25, .76),
    "nose glint": ("#ffe3d0", "#efb9a2", .24, .70),
}
EYE_PARTS = ("Sclera ", "Iris ", "Pupil ", "Large catchlight ", "Small catchlight ", "Lashes ")


def ease(value):
    t = min(1, max(0, value))
    return t * t * (3 - 2 * t)


def adjust_part(name, point):
    x, y, z = point
    if name.startswith(("Bob tips ", "Side lock ")):
        tip = ease((1.321 - y) / .096)
        cheek = ease((1.415 - y) / .095) * (1 - tip)
        # Add fullness below the ears, then turn the last section inward.
        return (x * (1 + .11 * cheek - .12 * tip), y - .013 * tip,
                z + .017 * tip)
    if name == "Rounded bob shell":
        ends = ease((1.397 - y) / .116)
        return (x * (1 + .075 * ends), y,
                z * (1 + .065 * ends))
    if name.startswith(("Swept fringe ", "Fringe sheen ")):
        tip = ease((1.454 - y) / .106)
        return x * (1 + .028 * tip), y - .0025 * tip, z
    if name.startswith(EYE_PARTS):
        center = .040 if name.endswith(" L") else -.040
        x = center + (x - center) * 1.055
        y = 1.328 + (y - 1.328) * 1.045
    chin = ease((1.298 - y) / .075)
    return x * (1 - .105 * chin), y - .004 * chin, z - .003 * chin


def sculpt_head(model):
    for i, (name, material, points, faces, weights, morphs) in enumerate(model.parts):
        if name in ("Nose", "Nose bridge"):
            continue
        if not all(weight == [("head", 1.0)] for weight in weights) and not name.startswith(
            ("Bob tips ", "Side lock ")
        ):
            continue
        if name == "Single right hair clip":
            continue
        moved = [adjust_part(name, p) for p in points]
        corrected = {
            key: [base.sub(adjust_part(name, base.add(p, delta)), changed)
                  for p, delta, changed in zip(points, deltas, moved, strict=True)]
            for key, deltas in morphs.items()
        }
        model.parts[i] = (name, material, moved, faces, weights, corrected)
    model.parts = [part for part in model.parts if part[0] not in ("Nose", "Nose bridge")]
    center = adjust_part("Nose tip", (0, 1.295, .079))
    model.ellipsoid("Integrated nose tip", "skin", center, (.0078, .013, .009), "head")
    model.ellipsoid("Nose highlight", "nose glint", (-.002, center[1] + .002, .087),
                    (.0024, .0037, .0017), "head")


def channels(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


def preview_color(name):
    return channels(HEAD_MATERIALS[name][0]) if name in HEAD_MATERIALS else base.rgb(name)


def export_color(name):
    return preview_color(name) if name == "nose glint" else base.rgb(name)


def configure(document, indices, chains, head_meshes, *, version=VERSION):
    previous.configure_vrm(document, indices, chains)
    document["extensions"]["VRMC_vrm"]["meta"]["version"] = version
    document["extensionsUsed"].append("VRMC_materials_mtoon")
    material_map = {}
    for mesh in document["meshes"]:
        if mesh["name"] not in head_meshes:
            continue
        for primitive in mesh["primitives"]:
            index = primitive["material"]
            if index not in material_map:
                original = document["materials"][index]
                key = original["name"]
                if key not in HEAD_MATERIALS:
                    continue
                main, shade, shift, toony = HEAD_MATERIALS[key]
                material_map[index] = len(document["materials"])
                document["materials"].append({
                    **original,
                    "name": key + " MToon",
                    "pbrMetallicRoughness": {
                        **original["pbrMetallicRoughness"],
                        "baseColorFactor": [*(base.linear(c) for c in channels(main)), 1],
                    },
                    "extensions": {"VRMC_materials_mtoon": {
                        "specVersion": "1.0",
                        "shadeColorFactor": [base.linear(c) for c in channels(shade)],
                        "shadingShiftFactor": shift,
                        "shadingToonyFactor": toony,
                        "outlineWidthMode": "none",
                    }},
                })
            primitive["material"] = material_map[index]


def make_head_preview(path, before, after):
    size = (243, 232)
    stride = size[0] * 3
    angles = (0, -math.pi / 4, math.pi / 4, -math.pi / 2)
    columns = []
    for model, palette in ((before, base.rgb), (after, preview_color)):
        columns.append([
            base.render_view(model, size, angle, {}, palette=palette, viewport=(610, 925))
            for angle in angles
        ])
    total_width = size[0] * len(angles)
    combined = b"".join(panel[row * stride:(row + 1) * stride]
                        for panels in columns for row in range(size[1]) for panel in panels)
    base.write_png(path, total_width, size[1] * len(columns), combined)


def make_model():
    model = base.make_model()
    previous.facial_controls(model)
    return model, previous.add_secondary_rig(model)


def head_mesh_names(model):
    return {name for name, _, _, _, weights, _ in model.parts if all(
        all(joint == "head" or joint.startswith(("SideBob", "BackBob")) for joint, _ in group)
        for group in weights
    )}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model, chains = make_model()
    sculpt_head(model)
    head_meshes = head_mesh_names(model)
    stem = f"koyomi-vr-{VERSION}"
    base.VrmWriter().save(args.output_dir / (stem + ".vrm"), model, color=export_color,
                          configure=lambda doc, ids: configure(doc, ids, chains, head_meshes))
    if args.preview:
        before, _ = make_model()
        make_head_preview(args.output_dir / (stem + "-head-comparison.png"), before, model)
    print(f"{len(model.bones)} bones, {len(model.parts)} meshes, {len(head_meshes)} head meshes")


if __name__ == "__main__":
    main()
