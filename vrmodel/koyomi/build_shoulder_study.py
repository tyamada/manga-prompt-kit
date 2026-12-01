"""Build Koyomi's VRM with continuous cardigan armholes and sleeve skinning."""

import argparse
from pathlib import Path

import build_clothing_study as clothing
import build_pc_study as pc
import build_vrm as base


VERSION = "v02-alpha06"
TORSO_SEGMENTS = 48
SLEEVE_SEGMENTS = 24


def join_cardigan(model):
    torso = next(part for part in model.parts if part[0] == "Coral cardigan")
    name, material, torso_points, _, torso_weights, _ = torso
    # Add a ring below the collar to keep the armhole on the shoulder.
    top_ring = 8
    offset = top_ring * TORSO_SEGMENTS
    shoulder_ring = [
        (.38 * outer[0] + .62 * inner[0], 1.158, .56 * outer[2] + .44 * inner[2])
        for outer, inner in zip(torso_points[offset - TORSO_SEGMENTS:offset],
                                torso_points[offset:], strict=True)
    ]
    points = torso_points[:offset] + shoulder_ring + torso_points[offset:]
    weights = torso_weights[:offset] + [[("chest", 1)]] * TORSO_SEGMENTS + torso_weights[offset:]
    armholes = set()
    sleeves = {part[0]: part for part in model.parts if part[0] in ("right sleeve", "left sleeve")}
    faces = []

    for side, center, first in (("left", 0, 12), ("right", 24, 0)):
        low, high = 6, top_ring
        start, end = center - 5, center + 5
        armholes.update((row, column % TORSO_SEGMENTS)
                        for row in range(low, high) for column in range(start, end))

        # Follow the torso face winding around the opening, starting on top.
        outline = [(high, column) for column in range(center, start - 1, -1)]
        outline += [(row, start) for row in range(high - 1, low, -1)]
        outline += [(low, column) for column in range(start, end + 1)]
        outline += [(row, end) for row in range(low + 1, high)]
        outline += [(high, column) for column in range(end, center, -1)]
        seam = [row * TORSO_SEGMENTS + column % TORSO_SEGMENTS for row, column in outline]
        assert len(seam) == SLEEVE_SEGMENTS

        _, _, sleeve_points, _, sleeve_weights, _ = sleeves[side + " sleeve"]
        count = len(sleeve_points) // SLEEVE_SEGMENTS
        order = [(first + i) % SLEEVE_SEGMENTS for i in range(SLEEVE_SEGMENTS)]
        arm = side + "UpperArm"
        seam_points = [points[i] for i in seam]
        first_sleeve_ring = [sleeve_points[3 * SLEEVE_SEGMENTS + i] for i in order]
        rings = seam.copy()
        for fraction, arm_weight in ((.40, .24), (.72, .68)):
            rings.extend(range(len(points), len(points) + SLEEVE_SEGMENTS))
            points.extend(base.add(base.mul(a, 1 - fraction), base.mul(b, fraction))
                          for a, b in zip(seam_points, first_sleeve_ring, strict=True))
            weights.extend([[("chest", 1 - arm_weight), (arm, arm_weight)]] * SLEEVE_SEGMENTS)
        for row in range(3, count):
            rings.extend(range(len(points), len(points) + SLEEVE_SEGMENTS))
            points.extend(sleeve_points[row * SLEEVE_SEGMENTS + i] for i in order)
            weights.extend(sleeve_weights[row * SLEEVE_SEGMENTS + i] for i in order)
        faces.extend(tuple(rings[i] for i in face)
                     for face in base.grid_faces(len(rings) // SLEEVE_SEGMENTS,
                                                 SLEEVE_SEGMENTS, wrap=True))
        end_ring = rings[-SLEEVE_SEGMENTS:]
        faces.extend((end_ring[0], end_ring[i + 1], end_ring[i])
                     for i in range(1, SLEEVE_SEGMENTS - 1))

    for index, face in enumerate(base.grid_faces(10, TORSO_SEGMENTS, wrap=True)):
        if divmod(index // 2, TORSO_SEGMENTS) not in armholes:
            faces.append(face)
    last = 9 * TORSO_SEGMENTS
    faces.extend((0, i, i + 1) for i in range(1, TORSO_SEGMENTS - 1))
    faces.extend((last, last + i + 1, last + i) for i in range(1, TORSO_SEGMENTS - 1))

    # Remove the unused vertices inside the torso cutouts.
    used = sorted({i for face in faces for i in face})
    remap = {old: new for new, old in enumerate(used)}
    garment = (name, material, [points[i] for i in used],
               [tuple(remap[i] for i in face) for face in faces], [weights[i] for i in used], {})
    model.parts = [garment if part is torso else part
                   for part in model.parts if part[0] not in sleeves]


def comparison(path, before, after, pixels):
    size = (360, 240)
    stride = size[0] * 3
    views = [
        (0, {"rightUpperArm": 76, "leftUpperArm": -76}),
        (-.65, {"rightUpperArm": 76, "leftUpperArm": -76}),
        (-.35, {"rightUpperArm": 18, "leftUpperArm": -68, "rightLowerArm": 36}),
    ]
    rows = []
    def palette(material):
        return pc.lit_color("Head" if material == "nose glint" else "Body", material)

    for model in (before, after):
        textures = clothing.preview_textures(model, pixels)
        rows.append([
            base.render_view(model, size, yaw, pose, palette=palette,
                             viewport=(730, 984), surface_texture=textures)
            for yaw, pose in views
        ])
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
    before = base.Model()
    before.bones, before.parts = model.bones, model.parts
    join_cardigan(model)
    stem = f"koyomi-vr-{VERSION}"
    pixels = clothing.save_model(args.output_dir / f"{stem}.vrm", model, chains,
                                 version=VERSION, generator=Path(__file__).name)
    if args.preview:
        comparison(args.output_dir / f"{stem}-shoulder-comparison.png", before, model, pixels)


if __name__ == "__main__":
    main()
