"""Build Koyomi VRM v02-alpha01 and optional previews with Python 3.10+."""

import argparse
import math
from pathlib import Path

import build_vrm as base

ROOT = Path(__file__).resolve().parent
VERSION = "v02-alpha01"
CUSTOM = ("idea", "letsTry", "noticed")

# Offsets from the v01 normal pose. Brow values are per side in avatar space.
BROWS = {
    "happy": (.003, .003, -.08),
    "surprised": (.009, .009, -.04),
    "idea": (.009, .004, -.18),
    "letsTry": (-.003, -.003, .22),
    "noticed": (.007, .001, .12),
}
MOUTHS = {
    "idea": (1.02, .0043, .0045, .0012),
    "letsTry": (1.19, .0051, .006, 0),
    "noticed": (.76, .0016, .0012, -.0021),
}


def facial_controls(model):
    for name, _, points, _, _, morphs in model.parts:
        if name.startswith("Brow "):
            left = name.endswith(" L")
            for key, (left_lift, right_lift, slope) in BROWS.items():
                lift = left_lift if left else right_lift
                morphs[key] = []
                for x, y, _ in points:
                    dy = lift + slope * (abs(x) - .040)
                    morphs[key].append((0, dy, base.face_z(x, y + dy) - base.face_z(x, y)))
        if "blink" in morphs:
            side = 1 if name.endswith(" L") else -1
            delta = []
            for x, y, z in points:
                lane = (x - .040 * side) / .025
                t = max(-1, min(1, lane))
                curve = 1.328 - .0045 * (1 - t * t) - .004 * t * t - .002 * t * side
                if name.startswith("Lashes "):
                    neutral = 1.328 + .0178 * math.sqrt(1 - t * t) - .004 * t * t - .002 * t * side
                    new_y = curve + (y - neutral)
                    depth = z - base.face_z(x, y)
                else:
                    new_y = curve + (y - 1.328) * .025
                    depth = -.00055
                delta.append((0, new_y - y, base.face_z(x, new_y) + depth - z))
            morphs["blink"] = delta
            morphs["blinkLeft" if side == 1 else "blinkRight"] = delta
        if "lookUp" in morphs:
            morphs["idea"] = [base.mul(delta, .68) for delta in morphs["lookUp"]]
            morphs["noticed"] = [base.mul(delta, .83) for delta in morphs["lookRight"]]
        if name == "Mouth opening":
            for key, (width, opening, lift, skew) in MOUTHS.items():
                morphs[key] = []
                for i, (x, y, _) in enumerate(points):
                    t = x / .019
                    edge = 1 if i % 2 == 0 else -1
                    nx = x * width
                    ny = y + edge * opening * (1 - t * t) + lift * t * t + skew * t
                    morphs[key].append((nx - x, ny - y, base.face_z(nx, ny) - base.face_z(x, y)))


def add_secondary_rig(model):
    """Provide six separate joint chains and weight only their deforming mesh regions."""
    chains = {}
    for side, sign in (("R", -1), ("L", 1)):
        for group, parent, xs, ys, zs in (
            ("SideBob", "head", (.089, .103, .091), (1.340, 1.273, 1.239), (.034, .017, .032)),
            ("BackBob", "head", (.090, .079, .066), (1.320, 1.266, 1.226), (-.071, -.084, -.066)),
            ("Ribbon", "chest", (.013, .026, .035), (1.116, 1.087, 1.062), (.079, .077, .072)),
        ):
            prefix = group + side
            joints = tuple(prefix + suffix for suffix in ("Root", "Mid", "Tip"))
            chains[prefix] = parent, joints
            for joint, x, y, z in zip(joints, xs, ys, zs):
                model.bone(joint, parent, (sign * x, y, z))
                parent = joint

    for i, (name, material, points, faces, weights, morphs) in enumerate(model.parts):
        # The cap, front fringe, hair clip, bow loops and knot retain the original rig.
        if name.startswith("Side lock "):
            prefix = "SideBob" + name[-2]
        elif name.startswith("Bob tips "):
            prefix = "BackBob" + name[-2]
        elif name.startswith("Ribbon tail "):
            prefix = "Ribbon" + name[-1]
        else:
            continue
        anchor, (root, middle, _) = chains[prefix]
        top = model.bones[root][1][1]
        midpoint = model.bones[middle][1][1]
        weights = []
        for _, y, _ in points:
            factor = max(0, min(1, (top - y) / (top - midpoint)))
            if factor <= .5:
                blend = factor * 2
                pair = [(anchor, 1 - blend), (root, blend)]
            else:
                blend = (factor - .5) * 2
                pair = [(root, 1 - blend), (middle, blend)]
            weights.append([(joint, amount) for joint, amount in pair if amount > 0])
        model.parts[i] = (name, material, points, faces, weights, morphs)
    return chains


def configure_vrm(document, indices, chains):
    vrm = document["extensions"]["VRMC_vrm"]
    vrm["meta"]["version"] = VERSION
    human = vrm["humanoid"]["humanBones"]
    for _, joints in chains.values():
        for joint in joints:
            del human[joint]
    for annotation in vrm["firstPerson"]["meshAnnotations"]:
        mesh_name = document["nodes"][annotation["node"]]["name"]
        if mesh_name.startswith(("Bob tips ", "Side lock ")):
            annotation["type"] = "thirdPersonOnly"

    expressions = vrm["expressions"]
    preset = expressions["preset"]
    expressions["custom"] = {key: preset.pop(key) for key in CUSTOM}
    for key in ("idea", "noticed"):
        expressions["custom"][key]["overrideLookAt"] = "block"
    preset["surprised"]["overrideMouth"] = "blend"

    colliders = []
    for bone, offset, radius in (
        ("head", (0, .066, -.022), .084), ("neck", (0, .029, .007), .038),
        ("chest", (0, .072, -.001), .063),
    ):
        colliders.append({"node": indices[bone], "shape": {"sphere": {
            "offset": offset, "radius": radius,
        }}})
    springs = []
    for name, (anchor, joints) in chains.items():
        ribbon = anchor == "chest"
        springs.append({
            "name": name,
            "colliderGroups": [1 if ribbon else 0],
            "joints": [
                {"node": indices[joint], "hitRadius": radius, "stiffness": stiffness,
                 "gravityPower": gravity, "gravityDir": [0, -1, 0], "dragForce": drag}
                for joint, radius, stiffness, gravity, drag in zip(
                    joints,
                    (.003, .004, .003) if ribbon else (.006, .009, .005),
                    (.95, .79, .70) if ribbon else (1.05, .88, .76),
                    (.05, .08, .09) if ribbon else (.04, .07, .09),
                    (.61, .56, .53) if ribbon else (.65, .58, .55),
                )
            ],
        })
    document["extensionsUsed"].append("VRMC_springBone")
    document["extensions"]["VRMC_springBone"] = {
        "specVersion": "1.0",
        "colliders": colliders,
        "colliderGroups": [
            {"name": "Bob clearance", "colliders": [0, 1]},
            {"name": "Ribbon clearance", "colliders": [2]},
        ],
        "springs": springs,
    }


def panel_sheet(path, model, panels, columns, size, viewport=None):
    width, height = size
    images = [base.render_view(model, size, yaw, pose, expression, viewport=viewport)
              for yaw, pose, expression in panels]
    stride = width * 3
    gap = 6
    seam = bytes((232, 221, 222))
    full_width = columns * width + gap * (columns - 1)
    groups = []
    for i in range(0, len(images), columns):
        group = images[i:i + columns]
        groups.append(b"".join(
            (seam * gap).join(image[y * stride:(y + 1) * stride] for image in group)
            for y in range(height)
        ))
    pixels = (seam * full_width * gap).join(groups)
    base.write_png(path, full_width, len(groups) * height + (len(groups) - 1) * gap, pixels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model = base.make_model()
    facial_controls(model)
    chains = add_secondary_rig(model)
    name = f"koyomi-vr-{VERSION}"
    base.VrmWriter().save(args.output_dir / f"{name}.vrm", model,
                          configure=lambda document, indices: configure_vrm(document, indices, chains))
    if args.preview:
        rest = {"rightUpperArm": 66, "leftUpperArm": -66}
        wave = {**rest, "rightUpperArm": 22, "rightLowerArm": -102, "rightHand": 6,
                "SideBobLRoot": 10, "SideBobLMid": 8, "SideBobRRoot": 8,
                "BackBobLRoot": 10, "BackBobRRoot": 9, "RibbonLRoot": 11, "RibbonRRoot": 8}
        panel_sheet(args.output_dir / f"{name}-preview.png", model, [
            (0, rest, None), (math.pi / 2, rest, None), (math.pi, rest, None),
            (-.32, wave, "happy"),
        ], 4, (300, 560))
        panel_sheet(args.output_dir / f"{name}-expressions.png", model, [
            (yaw, rest, key) for yaw, key in (
                (0, None), (-.15, "happy"), (-.22, "surprised"),
                (0, "idea"), (0, "letsTry"), (.20, "noticed"),
            )
        ], 3, (256, 222), (620, 955))
    print(f"{len(model.bones)} bones, {len(model.parts)} meshes, "
          f"{sum(len(part[3]) for part in model.parts)} triangles, {len(chains)} spring chains")


if __name__ == "__main__":
    main()
