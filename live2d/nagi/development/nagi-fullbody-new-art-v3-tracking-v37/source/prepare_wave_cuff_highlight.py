"""Blend the upper cuff seam edge along its curve, preserving the ink ridge."""

import argparse
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.with_name(ROOT.name.removesuffix("37") + "36") / "source"))
from prepare_wave_cuff_recovery import (
    SCALE, SX, SY, WEIGHTS, ease, hand_coordinates, inputs, read_sprite, remap, rows_in, seam_ridge,
)


def soften_highlight(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cosine = np.dot(ref_direction, direction)
    sine = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    columns, ridge = seam_ridge(cel, center, ref_center, cosine, sine)

    x = SX - center[0]
    y = SY - center[1]
    ref_x = x * cosine + y * sine + ref_center[0]
    ref_y = -x * sine + y * cosine + ref_center[1]
    distance = ref_y - np.interp(ref_x, columns, ridge)

    def sample(local_x, local_y):
        dx = local_x - ref_center[0]
        dy = local_y - ref_center[1]
        u = (center[0] + dx * cosine - dy * sine - 20) / SCALE - .5
        v = (center[1] + dx * sine + dy * cosine) / SCALE - .5
        return remap(cel, u, v)

    # Smooth along the ink line in cuff-local coordinates. Limit the result
    # to nearby cloth brightness so a white fringe cannot follow the seam.
    sum_rgb = np.zeros_like(cel[..., :3])
    total = np.zeros_like(distance)
    for offset, weight in ((-2.5, 1), (-1.25, 2), (0, 3), (1.25, 2), (2.5, 1)):
        shifted_x = ref_x + offset
        rgb = sample(shifted_x, np.interp(shifted_x, columns, ridge) + distance)
        valid_weight = weight * (rgb[..., 3] > .97)
        sum_rgb += valid_weight[..., None] * rgb[..., :3]
        total += valid_weight
    smooth = sum_rgb / np.maximum(total[..., None], 1)
    cloth = sample(ref_x, np.interp(ref_x, columns, ridge) - 4.4)
    excess = np.mean(smooth - cloth[..., :3], axis=2)
    target = smooth - np.maximum(excess - .016, 0)[..., None]

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = (red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20)
    hand = cv2.dilate(skin.astype("uint8"), np.ones((5, 5), dtype="uint8"))
    upper = -distance
    band = ease((upper - .82) / .72) * ease((4.2 - upper) / 1.35)
    across = ease((ref_x - 210) / 3) * ease((237 - ref_x) / 3)
    mask = (1 - (1 - strength)**2) * band * across
    mask *= (alpha > .97) & (cloth[..., 3] > .97) & (total > 0) & (SX < 243) & (hand == 0)

    adjusted = cel.copy()
    difference = np.clip(np.mean(target - cel[..., :3], axis=2), -.14, .035)
    adjusted[..., :3] = np.clip(cel[..., :3] + (mask * difference)[..., None], 0, 1)
    assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
    assert np.array_equal(adjusted[..., 3], cel[..., 3])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v36", "tracking-v37")
                    .replace("追従 v36", "追従 v37"), encoding="utf8")
    rows = {row[0]: row for row in rows_in(base)}
    reference = hand_coordinates(read_sprite(base, rows["WaveJoined19_047"]))
    for pose, strength in WEIGHTS.items():
        name = f"WaveJoined19_{pose:03d}"
        row = rows[name]
        cel = read_sprite(base, row)
        adjusted = soften_highlight(cel, reference, strength)
        sprite = Image.fromarray(np.rint(adjusted * 255).astype("uint8"), "RGBA")
        box = sprite.getbbox()
        assert box[:2] == tuple(map(int, row[1:3]))
        sprite.crop(box).save(work / f"{name}.png", optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    main(args.base, args.work)
