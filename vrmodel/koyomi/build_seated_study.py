"""Build Koyomi's VRM with skirt weighting for a seated pose."""

import argparse
import math
from pathlib import Path

import build_clothing_study as clothing
import build_hand_study as hand
import build_pc_study as pc
import build_shoulder_study as shoulder
import build_skirt_study as skirt
import build_vrm as base


VERSION = "v02-alpha08"
POSES = {
    "standing": (0, 0, 0, 0),
    "lowering": (55, 55, 65, 65),
    "seated": (88, 88, 90, 90),
    "staggered": (78, 92, 85, 97),
}


def adjust_drape(model):
    for i, (name, material, points, faces, _, morphs) in enumerate(model.parts):
        if name not in skirt.SKIRT_PARTS:
            continue
        weights = []
        for x, y, z in points:
            # The front panel follows the lap. The back stays on the pelvis.
            height = clothing.head.ease((.763 - y) / .077)
            front = clothing.head.ease((z + .052) / .106)
            follow = height * (.08 + .64 * front)
            side = clothing.head.ease((x + .095) / .190)
            weights.append([("hips", 1 - follow), ("leftUpperLeg", follow * side),
                            ("rightUpperLeg", follow * (1 - side))])
        model.parts[i] = name, material, points, faces, weights, morphs


def seat_angles(pose):
    lh, rh, lk, rk = pose
    return {"leftUpperLeg": -lh, "rightUpperLeg": -rh,
            "leftLowerLeg": lk, "rightLowerLeg": rk}


def posed_vertices(model, points, weights, angles):
    """Apply hierarchical X-axis rotation and linear-blend skinning."""
    def rotate(point, angle):
        x, y, z = point
        c, s = math.cos(angle), math.sin(angle)
        return x, c * y - s * z, s * y + c * z

    poses = {}
    for name, (parent, origin) in model.bones.items():
        angle = math.radians(angles.get(name, 0))
        pivot = origin
        if parent:
            parent_pivot, parent_angle = poses[parent]
            pivot = base.add(parent_pivot, rotate(base.sub(origin, model.bones[parent][1]), parent_angle))
            angle += parent_angle
        poses[name] = pivot, angle

    result = []
    for point, influence in zip(points, weights, strict=True):
        position = (0, 0, 0)
        for name, weight in influence:
            pivot, angle = poses[name]
            transformed = base.add(pivot, rotate(base.sub(point, model.bones[name][1]), angle))
            position = base.add(position, base.mul(transformed, weight))
        result.append(position)
    return result


def comparison(path, before, after, pixels):
    size = (330, 305)
    stride = size[0] * 3
    views = (("standing", 0), ("lowering", .86), ("seated", 1.19), ("seated", -.42))
    arms_down = {"rightUpperArm": 76, "leftUpperArm": -76}
    rows = []
    for model in (before, after):
        textures = clothing.preview_textures(model, pixels)
        panels = []
        for pose, yaw in views:
            angles = seat_angles(POSES[pose])
            posed = base.Model()
            posed.bones = model.bones
            for name, material, points, faces, weights, morphs in model.parts:
                points = posed_vertices(model, points, weights, angles)
                posed.surface(name, material, points, faces, weights, morphs)
            panels.append(base.render_view(posed, size, yaw, arms_down,
                                           palette=lambda mat: pc.lit_color(
                                               "Head" if mat == "nose glint" else "Body", mat),
                                           viewport=(480, 550), surface_texture=textures))
        rows.append(panels)
    data = b"".join(panel[y * stride:(y + 1) * stride] for row in rows
                    for y in range(size[1]) for panel in row)
    base.write_png(path, size[0] * len(views), size[1] * len(rows), data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=clothing.head.ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model, chains = clothing.make_clothing()
    shoulder.join_cardigan(model)
    hand.rebuild_hands(model)
    before = base.Model()
    before.bones, before.parts = model.bones, model.parts.copy()
    adjust_drape(model)
    stem = f"koyomi-vr-{VERSION}"
    pixels = clothing.save_model(args.output_dir / f"{stem}.vrm", model, chains,
                                 version=VERSION, generator=Path(__file__).name)
    if args.preview:
        comparison(args.output_dir / f"{stem}-seated-comparison.png", before, model, pixels)


if __name__ == "__main__":
    main()
