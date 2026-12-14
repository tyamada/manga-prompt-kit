"""Level the lower cuff seam while preserving the wrist join and sleeve outline."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V31_SOURCE = ROOT.with_name(ROOT.name.removesuffix("32") + "31") / "source"
sys.path.insert(0, str(V31_SOURCE))
from prepare_wave_wrist_join import (SCALE, SX, SY, X, Y, ease, hand_coordinates,
                                      inputs, read_sprite, remap, rows_in)

WEIGHTS = {44: .10, 45: .35, 46: .70, 47: 1., 48: .72, 49: .40, 50: .11}


def adjust_cuff(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cos = np.dot(ref_direction, direction)
    sin = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    x, y = SX - center[0], SY - center[1]
    ref_x = x * cos + y * sin + ref_center[0]
    ref_y = -x * sin + y * cos + ref_center[1]

    # Match the reference seam: lower its outer end and lift its inner end.
    # The upper cuff and wrist contact are outside the deformable area.
    weight = (strength * ease((ref_x - 204) / 8) * ease((244 - ref_x) / 8)
              * ease((ref_y - 307) / 9) * ease((338 - ref_y) / 12))
    dy = weight * np.clip((224 - ref_x) * .23, -2.4, 2.4)
    dx = -weight * 1.1
    sample_x = X - (dx * cos - dy * sin) / SCALE
    sample_y = Y - (dx * sin + dy * cos) / SCALE

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = ((red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20))
    hand = cv2.dilate(skin.astype("uint8"), np.ones((9, 9), dtype="uint8"))
    sample_has_hand = cv2.remap(hand, sample_x.astype("float32"), sample_y.astype("float32"),
                                cv2.INTER_NEAREST)
    drawn = remap(cel, sample_x, sample_y)
    overlap = ease((np.minimum(cel[..., 3], drawn[..., 3]) - .75) / .22)
    blend = overlap * ((hand | sample_has_hand) == 0) * (SX < 244) * (weight > .001)
    # Use one warped seam. Only the fading edge uses the two colour samples.
    adjusted = cel.copy()
    adjusted[..., :3] += (drawn[..., :3] - cel[..., :3]) * blend[..., None]
    assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for filename in inputs(base):
        copyfile(base / filename, work / filename)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v31", "tracking-v32")
                    .replace("追従 v31", "追従 v32"), encoding="utf8")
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
        original = read_sprite(base, row)
        adjusted = adjust_cuff(original, reference, WEIGHTS[pose])
        assert np.array_equal(original[..., 3], adjusted[..., 3])
        assert np.array_equal(original[SX >= 244], adjusted[SX >= 244])
        sprite = Image.fromarray(np.rint(np.clip(adjusted, 0, 1) * 255).astype("uint8"), "RGBA")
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
