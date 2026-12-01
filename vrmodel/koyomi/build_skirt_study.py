"""Build Koyomi's v02-alpha03 skirt clearance study."""

import argparse
import math
from pathlib import Path

import build_head_study as head
import build_vrm as base


VERSION = "v02-alpha03"
SKIRT_PARTS = {"Pleated skirt skirt", "Pleated skirt fold", "Inner skirt lining"}


def adjust_skirt(model):
    for index, (name, material, points, faces, weights, morphs) in enumerate(model.parts):
        if name not in SKIRT_PARTS:
            continue
        adjusted_points, adjusted_weights = [], []
        for x, y, z in points:
            hem = head.ease((.763 - y) / .152)
            # Keep the waist fitted and give the lower pleats room around the thighs.
            adjusted_points.append((x * (1 + .14 * hem), y,
                                    -.004 + (z + .004) * (1 + .30 * hem)))

            # Blend across the front and back so adjacent pleats move together.
            thigh_weight = .22 * hem
            right_share = head.ease((.09 - x) / .18)
            adjusted_weights.append([
                ("hips", 1 - thigh_weight),
                ("rightUpperLeg", thigh_weight * right_share),
                ("leftUpperLeg", thigh_weight * (1 - right_share)),
            ])
        model.parts[index] = name, material, adjusted_points, faces, adjusted_weights, morphs


def comparison(path, before, after):
    size = (260, 180)
    stride = size[0] * 3
    views = ((0, {}), (math.pi / 8, {"rightUpperLeg": -24}),
             (-math.pi / 8, {"leftUpperLeg": 24}))
    rows = [[base.render_view(model, size, yaw, pose,
                              palette=head.preview_color, viewport=(350, 335))
             for yaw, pose in views] for model in (before, after)]
    pixels = b"".join(panel[y * stride:(y + 1) * stride]
                      for row in rows for y in range(size[1]) for panel in row)
    base.write_png(path, size[0] * len(views), size[1] * len(rows), pixels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=head.ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    model, chains = head.make_model()
    head.sculpt_head(model)
    if args.preview:
        before, _ = head.make_model()
        head.sculpt_head(before)
    adjust_skirt(model)

    stem = f"koyomi-vr-{VERSION}"
    head_meshes = head.head_mesh_names(model)
    base.VrmWriter().save(
        args.output_dir / f"{stem}.vrm", model, color=head.export_color,
        configure=lambda document, indices: head.configure(
            document, indices, chains, head_meshes, version=VERSION),
    )
    if args.preview:
        comparison(args.output_dir / f"{stem}-skirt-comparison.png", before, model)


if __name__ == "__main__":
    main()
