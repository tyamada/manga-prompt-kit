"""Build Koyomi's VRM with articulated fingers and a repositioned thumb."""

import argparse
import math
from pathlib import Path

import build_clothing_study as clothing
import build_shoulder_study as shoulder
import build_vrm as base


VERSION = "v02-alpha07"
FINGERS = (
    ("Index", .545, 1.150, .045, .0044),
    ("Middle", .550, 1.140, .051, .0045),
    ("Ring", .547, 1.130, .045, .0042),
    ("Little", .542, 1.120, .036, .0037),
)
JOINTS = ("Proximal", "Intermediate", "Distal")


def rebuild_hands(model):
    for side, sign in (("left", 1), ("right", -1)):
        hand = side + "Hand"
        names = {side + " " + finger for finger, *_ in FINGERS} | {side + " thumb"}
        replacements = base.Model()
        for finger, root_x, y, length, radius in FINGERS:
            joints = [side + finger + suffix for suffix in JOINTS]
            knuckles = (0, .43, .75)
            parent = hand
            z = .003
            for joint, t in zip(joints, knuckles, strict=True):
                model.bones[joint] = parent, (sign * (root_x + length * t), y, z)
                parent = joint
            controls, weights = [], []
            # Three rings around each joint spread the rotation across the skin.
            for i, (joint, t) in enumerate(zip(joints, knuckles, strict=True)):
                previous = [hand, *joints][i]
                for offset, blend in ((-.09, .05), (0, .50), (.09, .95)):
                    u = t + offset
                    r = radius * (1 - .30 * max(0, u))
                    controls.append(((sign * (root_x + length * u), y, z), r, r * .87))
                    weights.append([(previous, 1 - blend), (joint, blend)])
            for t, taper in ((.94, .56), (1, .28)):
                r = radius * taper
                controls.append(((sign * (root_x + length * t), y, z), r, r))
                weights.append([(joints[-1], 1)])
            replacements.tube(side + " " + finger, "skin", controls, weights, segments=12)

        thumb = [side + "Thumb" + suffix for suffix in ("Metacarpal", "Proximal", "Distal")]
        # The thumb extends from the index-finger side of the palm, on its inside face.
        landmarks = [(sign * x, y, z) for x, y, z in (
            (.499, 1.140, .001), (.521, 1.160, .012),
            (.536, 1.167, .016), (.548, 1.169, .019),
        )]
        for name, parent, point in zip(thumb, [hand, *thumb[:2]], landmarks[:3], strict=True):
            model.bones[name] = parent, point
        controls, weights = [], []
        for i, (a, b) in enumerate(zip(landmarks, landmarks[1:])):
            previous, joint = ([hand, *thumb][i], thumb[i])
            for t, r in ((0, (.0065, .0067, .0046)[i]), (.30, (.0080, .0060, .0042)[i]),
                         (.73, (.0072, .0052, .0036)[i])):
                blend = (.25, .50, .50)[i] if t == 0 else (.60 if t == .30 else .95)
                point = base.add(a, base.mul(base.sub(b, a), t))
                controls.append((point, r, r * .84))
                weights.append([(previous, 1 - blend), (joint, blend)])
        controls.append((landmarks[-1], .0017, .0017))
        weights.append([(thumb[-1], 1)])
        replacements.tube(side + " thumb", "skin", controls, weights, segments=12)
        parts = {part[0]: part for part in replacements.parts}
        model.parts = [parts[part[0]] if part[0] in names else part for part in model.parts]


def grip_angles(side, amount):
    # Flexion toward the palm rotates about Y. The thumb also swings across the palm.
    angles = {side + finger + joint: (angle * amount, 0)
              for finger, *_ in FINGERS
              for joint, angle in zip(JOINTS, (66, 78, 48), strict=True)}
    for suffix, pitch, swing in (("Metacarpal", 22, -29), ("Proximal", 19, -20),
                                 ("Distal", 12, -8)):
        angles[side + "Thumb" + suffix] = pitch * amount, swing * amount
    return angles


def hand_vertices(model, points, weights, side, amount):
    """Apply the same hierarchical linear blend as the rendered VRM."""
    sign = 1 if side == "left" else -1
    angles = grip_angles(side, amount)

    def transform(point, joint):
        while joint in angles:
            parent, origin = model.bones[joint]
            pitch, swing = angles[joint]
            x, y, z = base.sub(point, origin)
            theta = math.radians(-sign * pitch)
            px = x * math.cos(theta) + z * math.sin(theta)
            pz = z * math.cos(theta) - x * math.sin(theta)
            turn = base.rotate_z((px, y, pz), math.radians(sign * swing))
            point = base.add(origin, turn)
            joint = parent
        return point

    posed = []
    for point, influence in zip(points, weights, strict=True):
        position = (0, 0, 0)
        for joint, weight in influence:
            position = base.add(position, base.mul(transform(point, joint), weight))
        posed.append(position)
    return posed


def comparison(path, before, after, pixels):
    size = (300, 250)
    stride = size[0] * 3
    rows = []
    side = "left"
    names = {side + " " + finger for finger, *_ in FINGERS}
    names.update((side + " palm", side + " thumb", side + " ribbed cuff"))
    for model in (before, after):
        textures = clothing.preview_textures(model, pixels)
        panels = []
        for amount, tilt, yaw in ((0, .22, -.15), (.58, .22, -.15), (1, -.55, .50)):
            posed = base.Model()
            posed.bones = model.bones
            for name, material, points, faces, weights, _ in model.parts:
                if name not in names:
                    continue
                centered = []
                for x, y, z in hand_vertices(model, points, weights, side, amount):
                    y -= 1.143
                    centered.append((x - .532, y * math.cos(tilt) - z * math.sin(tilt),
                                     y * math.sin(tilt) + z * math.cos(tilt)))
                posed.surface(name, material, centered, faces, weights)
            panels.append(base.render_view(posed, size, yaw, {}, viewport=(1860, 125),
                                           surface_texture=textures))
        rows.append(panels)
    data = b"".join(panel[y * stride:(y + 1) * stride] for row in rows
                    for y in range(size[1]) for panel in row)
    base.write_png(path, size[0] * 3, size[1] * 2, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=clothing.head.ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model, chains = clothing.make_clothing()
    shoulder.join_cardigan(model)
    before = base.Model()
    before.bones, before.parts = model.bones.copy(), model.parts
    rebuild_hands(model)
    stem = f"koyomi-vr-{VERSION}"
    pixels = clothing.save_model(args.output_dir / f"{stem}.vrm", model, chains,
                                 version=VERSION, generator=Path(__file__).name)
    if args.preview:
        comparison(args.output_dir / f"{stem}-hand-comparison.png", before, model, pixels)


if __name__ == "__main__":
    main()
