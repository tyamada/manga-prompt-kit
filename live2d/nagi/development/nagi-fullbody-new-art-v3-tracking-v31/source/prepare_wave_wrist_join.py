"""Round the cuff edge into the preserved wrist contour on the wave return."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V30_SOURCE = ROOT.with_name(ROOT.name.removesuffix("31") + "30") / "source"
sys.path.insert(0, str(V30_SOURCE))
from prepare_wave_finger_tips import (SCALE, SX, SY, X, Y, ease, hand_coordinates,
                                      inputs, read_sprite, remap, rows_in)

WEIGHTS = {44: .09, 45: .32, 46: .68, 47: 1., 48: .72, 49: .38, 50: .10}
# At the reference pose, the left cuff starts four pixels outside the line
# leading down from the wrist. Bring the edge in at that point only.
JOIN_ROWS = (297, 298.5, 299.5, 300.5, 301.5, 303, 304.5, 306.5, 309)
JOIN_SHIFT = (0, 0, 1.0, 3.8, 3.6, 2.7, 1.3, .45, 0)


def round_join(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cos = np.dot(ref_direction, direction)
    sin = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    x, y = SX - center[0], SY - center[1]
    ref_x = x * cos + y * sin + ref_center[0]
    ref_y = -x * sin + y * cos + ref_center[1]

    profile = np.interp(ref_y, JOIN_ROWS, JOIN_SHIFT)
    width = ease((ref_x - 196) / 9) * ease((219 - ref_x) / 6)
    shift = profile * width * strength
    sample_x = X - shift * cos / SCALE
    sample_y = Y - shift * sin / SCALE

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = ((red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20))
    wrist = cv2.dilate(skin.astype("uint8"), np.ones((3, 3), dtype="uint8"))
    from_wrist = cv2.remap(wrist, sample_x.astype("float32"), sample_y.astype("float32"),
                           cv2.INTER_NEAREST)
    enabled = (shift > .01) & ((wrist | from_wrist) == 0) & (SX < 236)
    result = np.where(enabled[..., None], remap(cel, sample_x, sample_y), cel)
    assert np.array_equal(result[wrist != 0], cel[wrist != 0])
    return result


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for filename in inputs(base):
        copyfile(base / filename, work / filename)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v30", "tracking-v31")
                    .replace("追従 v30", "追従 v31"), encoding="utf8")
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
        adjusted = round_join(original, reference, WEIGHTS[pose])
        assert np.array_equal(original[SX >= 236], adjusted[SX >= 236])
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
