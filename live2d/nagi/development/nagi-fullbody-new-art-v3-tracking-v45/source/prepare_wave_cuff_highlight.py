"""Suppress excess light along the sleeve side of the cuff seam, preserving the ink ridge."""

import argparse
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.with_name(ROOT.name.removesuffix("45") + "36") / "source"))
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

    # Limit the correction to the two remaining peaks in the sleeve-side band.
    # Match the shade directly past the band, while protecting the ink ridge.
    seam_y = np.interp(ref_x, columns, ridge)
    near = sample(ref_x, seam_y + 4.35)
    far = sample(ref_x, seam_y + 4.65)
    cloth = .55 * near + .45 * far
    excess = np.mean(cel[..., :3] - cloth[..., :3], axis=2)
    left_peak = np.exp(-.5 * (((ref_x - 221) / 1.20) ** 2 + ((distance - 2.20) / .75) ** 2))
    right_peak = np.exp(-.5 * (((ref_x - 228.8) / 1.75) ** 2 + ((distance - 2.48) / .90) ** 2))
    limit = .026 * left_peak + .030 * right_peak
    correction = np.minimum(np.maximum(excess + .018, 0), limit)

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = (red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20)
    hand = cv2.dilate(skin.astype("uint8"), np.ones((5, 5), dtype="uint8"))
    band = ease((distance - .96) / .62) * ease((3.85 - distance) / .75)
    across = ease((ref_x - 217) / 2) * ease((233 - ref_x) / 2)
    mask = (1 - (1 - strength)**2) * band * across
    mask *= (alpha > .97) & (np.minimum(near[..., 3], far[..., 3]) > .97) & (SX < 243) & (hand == 0)

    adjusted = cel.copy()
    adjusted[..., :3] = np.clip(cel[..., :3] - (mask * correction)[..., None], 0, 1)
    assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
    assert np.array_equal(adjusted[..., 3], cel[..., 3])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v44", "tracking-v45")
                    .replace("追従 v44", "追従 v45"), encoding="utf8")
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
