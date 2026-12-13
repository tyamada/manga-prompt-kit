"""Suppress excess light along the sleeve side of the cuff seam, preserving the ink ridge."""

import argparse
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.with_name(ROOT.name.removesuffix("46") + "36") / "source"))
from prepare_wave_cuff_recovery import (
    SX, SY, WEIGHTS, ease, hand_coordinates, inputs, read_sprite, rows_in, seam_ridge,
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

    # The remaining peak projects to x=226.7–227.7, just over two
    # model pixels on the sleeve side. Fade the correction from that spot.
    distance_along_seam = (ref_x - 226.95) / 1.15
    peak_distance = 1.30 + .27 * (ref_x - 227)
    distance_across_seam = (distance - peak_distance) / .62
    spot = np.exp(-.5 * (distance_along_seam**2 + distance_across_seam**2))
    band = ease((distance - .53) / .46) * ease((3.02 - distance) / .90)
    correction = .019 * spot * band * (1 - (1 - strength)**2)

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = (red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20)
    hand = cv2.dilate(skin.astype("uint8"), np.ones((5, 5), dtype="uint8"))
    correction *= (alpha > .97) & (SX < 243) & (hand == 0)

    adjusted = cel.copy()
    adjusted[..., :3] = np.clip(cel[..., :3] - correction[..., None], 0, 1)
    assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
    assert np.array_equal(adjusted[..., 3], cel[..., 3])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v45", "tracking-v46")
                    .replace("追従 v45", "追従 v46"), encoding="utf8")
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
