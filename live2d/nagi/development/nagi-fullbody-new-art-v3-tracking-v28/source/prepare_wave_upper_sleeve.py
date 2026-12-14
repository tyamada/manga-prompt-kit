"""Refine the upper sleeve and clean the cuff fold in the wave return."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V27_SOURCE = ROOT.with_name(ROOT.name.removesuffix("28") + "27") / "source"
sys.path.insert(0, str(V27_SOURCE))
from prepare_return_sleeve import SIZE, SX, SY, X, Y, SCALE, ease, inputs, wrist

# The centre is displayed at the 1.70-second wave-04 correspondence.
SHOULDER = {44: .12, 45: .32, 46: .69, 47: 1., 48: .86,
            49: .64, 50: .41, 51: .23, 52: .11, 53: .04}
# Use the single cuff fold from the same exposure in v26.
FOLD = {47: .08, 48: .67, 49: 1., 50: .86, 51: .57, 52: .22}


def read_sprite(work, row):
    name, x, y = row[:3]
    canvas = Image.new("RGBA", SIZE)
    with Image.open(work / f"{name}.png") as sprite:
        canvas.paste(sprite.convert("RGBA"), (int(x), int(y)))
    return np.asarray(canvas, dtype="float32") / 255


def protect_hand(cel):
    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = (red > .48) & (red - green > .045) & (red - blue > .07)
    return cv2.dilate((skin & (alpha > .15)).astype("uint8"),
                      np.ones((9, 9), dtype="uint8"))


def shift_upper_sleeve(cel, amount, hand):
    # The reference silhouette is about 12–18 px farther left above the elbow.
    # Pin the chest side of the patch and taper the shift before the cuff.
    horizontal = ease((SX - 222) / 16) * ease((280 - SX) / 35)
    vertical = ease((SY - 189) / 37) * ease((323 - SY) / 41)
    shift = (16 / SCALE) * horizontal * vertical * amount
    sample_x = X + shift
    pulls_hand = cv2.remap(hand, sample_x, Y, cv2.INTER_NEAREST)
    protected = (hand | pulls_hand) != 0
    sample_x = np.where(protected, X, sample_x)
    premultiplied = cel.copy()
    premultiplied[..., :3] *= cel[..., 3:]
    shifted = cv2.remap(premultiplied, sample_x, Y, cv2.INTER_LINEAR)
    np.divide(shifted[..., :3], shifted[..., 3:], out=shifted[..., :3],
              where=shifted[..., 3:] > 0)
    return np.where((sample_x != X)[..., None], shifted, cel)


def clean_fold(cel, older, amount, hand):
    x, y = wrist(cel)
    x, y = x * SCALE + 20, y * SCALE
    # Follow the top of the forearm, several pixels below the hand.
    centreline = x + np.clip(SY - y, 0, 58) * .39
    patch = (ease((SY - y - 6) / 9) * ease((y + 57 - SY) / 15)
             * ease((31 - abs(SX - centreline)) / 12))
    red, _, blue, alpha = older.transpose(2, 0, 1)
    fabric = ease((red - .25) / .13) * ease((blue - red + .018) / .05)
    overlap = ease((np.minimum(alpha, cel[..., 3]) - .8) / .15)
    gain = amount * patch * fabric * overlap * (hand == 0)
    result = cel.copy()
    result[..., :3] += (older[..., :3] - cel[..., :3]) * gain[..., None]
    return result


def rows_in(work):
    with (work / "sprites.csv").open(newline="", encoding="ascii") as stream:
        return list(csv.reader(stream))


def main(base, older, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v27", "tracking-v28")
                    .replace("追従 v27", "追従 v28"), encoding="utf8")
    rows = rows_in(base)
    older_rows = {row[0]: row for row in rows_in(older)}
    changed = set()
    for row in rows:
        name = row[0]
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(row[4])
        if pose not in SHOULDER:
            continue
        cel = read_sprite(base, row)
        hand = protect_hand(cel)
        adjusted = shift_upper_sleeve(cel, SHOULDER[pose], hand)
        if pose in FOLD:
            adjusted = clean_fold(adjusted, read_sprite(older, older_rows[name]), FOLD[pose], hand)
        assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
        sprite = Image.fromarray(np.rint(np.clip(adjusted, 0, 1) * 255).astype("uint8"), "RGBA")
        box = sprite.getbbox()
        sprite.crop(box).save(work / f"{name}.png", optimize=True)
        row[1:3] = map(str, box[:2])
        changed.add(pose)
    if changed != SHOULDER.keys():
        raise ValueError(f"Missing exposures: {SHOULDER.keys() - changed}")
    with (work / "sprites.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("older", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    main(args.base, args.older, args.work)
