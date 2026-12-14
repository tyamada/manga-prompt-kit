"""Deepen only the existing lower cuff seam around the wave-04 pose."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V33_SOURCE = ROOT.with_name(ROOT.name.removesuffix("34") + "33") / "source"
sys.path.insert(0, str(V33_SOURCE))
from prepare_wave_cuff_tones import (MODEL_X, MODEL_Y, SX, SY, WEIGHTS, ease,
                                      hand_coordinates, inputs, read_sprite,
                                      rows_in, soft_color)


def deepen_seam(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cosine = np.dot(ref_direction, direction)
    sine = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    x, y = SX - center[0], SY - center[1]
    ref_x = x * cosine + y * sine + ref_center[0]
    ref_y = -x * sine + y * cosine + ref_center[1]
    seam_y = np.interp(ref_x, MODEL_X, MODEL_Y)
    distance = ref_y - seam_y

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = ((red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20))
    hand = cv2.dilate(skin.astype("uint8"), np.ones((9, 9), dtype="uint8"))
    band = (ease((1.85 - abs(distance)) / .95) * ease((ref_x - 211) / 3)
            * ease((235 - ref_x) / 3) * ease((alpha - .91) / .06)
            * (SX < 241) * (hand == 0))
    fine = cel[..., :3] - soft_color(cel, 1.8)[..., :3]
    dark = np.minimum(np.mean(fine, axis=2), 0)
    # Preserve the chroma and the diffuse fabric shading on both sides of the line.
    adjustment = .53 * strength * band * dark
    adjusted = cel.copy()
    adjusted[..., :3] = np.clip(cel[..., :3] + adjustment[..., None], 0, 1)
    assert np.array_equal(adjusted[band == 0], cel[band == 0])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v33", "tracking-v34")
                    .replace("追従 v33", "追従 v34"), encoding="utf8")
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
        adjusted = deepen_seam(cel, reference, WEIGHTS[pose])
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
