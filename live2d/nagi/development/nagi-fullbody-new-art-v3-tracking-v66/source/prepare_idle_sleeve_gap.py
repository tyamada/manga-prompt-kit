"""Restore the two small gaps beside the sleeve in the idle artwork."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import ease, inputs

SCALE = .9375


def refine(source, left, top, strength, x_offset, notch):
    pixels = np.array(source.convert("RGBA"))
    y, x = np.indices(pixels.shape[:2], dtype=np.float32)
    sx, sy = (x + left) * SCALE + 20 - x_offset, (y + top) * SCALE
    alpha = pixels[:, :, 3].astype(np.float32) / 255
    edge = np.interp(sy[:, 0], (417, 426, 434, 443, 452, 459),
                     (246.5, 245, 244, 242.5, 240.5, 239)).astype(np.float32)[:, None]
    gap = (ease((5 - np.abs(sx - edge)) / 3) * ease((sy - 414) / 7)
           * ease((459 - sy) / 7) * (1 - ease((alpha - .46) / .46)))
    result = alpha + (alpha**2.8 - alpha) * gap * strength
    if notch:
        center = 250.65 + .11 * (sy - 415)
        notch_mask = (ease((4 - np.abs(sx - center)) / 2.2) * ease((sy - 405) / 6)
                      * ease((425 - sy) / 5) * (1 - ease((alpha - .58) / .4)))
        result += (alpha**3.2 - alpha) * notch_mask
    pixels[:, :, 3] = np.rint(np.clip(result, 0, 1) * 255).astype("uint8")
    return Image.fromarray(pixels, "RGBA")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    for name, strength, x_offset, notch in (("Body0000", 1., 0., True),
                                            ("BowJoined53_185", .38, 1.6, False)):
        with Image.open(base / f"{name}.png") as sprite:
            adjusted = refine(sprite, *rows[name], strength, x_offset, notch)
        adjusted.save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v65", "tracking-v66")
                    .replace("追従 v65", "追従 v66"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
