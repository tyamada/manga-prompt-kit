"""Reduce blur on either side of the wave-04 cuff seam without moving it."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V34_SOURCE = ROOT.with_name(ROOT.name.removesuffix("35") + "34") / "source"
sys.path.insert(0, str(V34_SOURCE))
from prepare_wave_cuff_seam import (MODEL_X, MODEL_Y, SX, SY, WEIGHTS, ease,
                                     hand_coordinates, inputs, read_sprite, rows_in)
from prepare_wave_cuff_tilt import SCALE, X, Y, remap


def seam_ridge(cel, center, ref_center, cosine, sine):
    columns = np.arange(212, 235, dtype="float32")
    guess = np.interp(columns, MODEL_X, MODEL_Y)
    offsets = np.linspace(-1.25, 1.25, 11, dtype="float32")[:, None]
    x = columns - ref_center[0]
    y = guess + offsets - ref_center[1]
    map_x = (center[0] + x * cosine - y * sine - 20) / SCALE
    map_y = (center[1] + x * sine + y * cosine) / SCALE
    gray = cv2.cvtColor(cel[..., :3], cv2.COLOR_RGB2GRAY)
    ink = cv2.GaussianBlur(gray, (0, 0), 2.1) - gray
    response = cv2.remap(ink, map_x.astype("float32"), map_y.astype("float32"),
                         cv2.INTER_LINEAR)
    ridge = offsets[np.argmax(response, axis=0), 0]
    drift = cv2.GaussianBlur(ridge[None, :], (7, 1), 1.25)[0]
    return columns, guess + drift


def sharpen_cuff(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cosine = np.dot(ref_direction, direction)
    sine = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    x, y = SX - center[0], SY - center[1]
    ref_x = x * cosine + y * sine + ref_center[0]
    ref_y = -x * sine + y * cosine + ref_center[1]

    columns, ridge = seam_ridge(cel, center, ref_center, cosine, sine)
    distance = ref_y - np.interp(ref_x, columns, ridge)
    edge = abs(distance)
    # Step away from the ridge only on its soft sides. Maintain the line core,
    # the cuff's broad shading, and the current seam height.
    band = ease((edge - .67) / .55) * ease((2.65 - edge) / .95)
    shift = 1.02 * strength * band * np.sign(distance)
    far = remap(cel, X - shift * sine / SCALE, Y + shift * cosine / SCALE)
    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = ((red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20))
    hand = cv2.dilate(skin.astype("uint8"), np.ones((9, 9), dtype="uint8"))
    coverage = np.minimum(alpha, far[..., 3])
    support = (ease((ref_x - 211) / 3) * ease((235 - ref_x) / 3)
               * ease((coverage - .91) / .06) * (SX < 241) * (hand == 0))
    light = np.clip(np.mean(far[..., :3] - cel[..., :3], axis=2), 0, .100)
    # Offset the small spill from the brighter sides at export resolution.
    core_hold = .015 * strength * np.exp(-.5 * (distance / .48) ** 2)
    adjusted = cel.copy()
    adjusted[..., :3] = np.clip(cel[..., :3] + (support * (light - core_hold))[..., None], 0, 1)
    assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v34", "tracking-v35")
                    .replace("追従 v34", "追従 v35"), encoding="utf8")
    rows = rows_in(base)
    peak = next(row for row in rows if row[0] == "WaveJoined19_047")
    reference = hand_coordinates(read_sprite(base, peak))
    changed = set()
    for row in rows:
        name = row[0]
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(row[4])
        if pose not in WEIGHTS:
            continue
        cel = read_sprite(base, row)
        adjusted = sharpen_cuff(cel, reference, WEIGHTS[pose])
        assert np.array_equal(cel[..., 3], adjusted[..., 3])
        sprite = Image.fromarray(np.rint(adjusted * 255).astype("uint8"), "RGBA")
        box = sprite.getbbox()
        sprite.crop(box).save(work / f"{name}.png", optimize=True)
        row[1:3] = map(str, box[:2])
        changed.add(pose)
    if changed != WEIGHTS.keys():
        raise ValueError(f"Missing exposures: {WEIGHTS.keys() - changed}")
    with (work / "sprites.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    main(args.base, args.work)
