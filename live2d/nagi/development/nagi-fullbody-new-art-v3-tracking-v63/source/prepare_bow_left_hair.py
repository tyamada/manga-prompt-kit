"""Restore the two openings between the screen-left hair strands in bow 03."""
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


def refine(source, left, top, strength):
    pixels = np.asarray(source.convert("RGBA")).copy()
    y, x = np.indices(pixels.shape[:2], dtype=np.float32)
    view_x = (x + left) * .9375 + 20
    view_y = (y + top) * .9375
    alpha = pixels[:, :, 3].astype(np.float32) / 255
    weight = (strength * ease((247 - view_x) / 9) * ease((view_y - 314) / 15)
              * ease((429 - view_y) / 12) * (1 - ease((alpha - .42) / .5)))
    # The narrow inner gap begins just below the wider gap between the outer strands.
    inner_gap = (ease((3 - np.abs(view_x - 235.85)) / 2)
                 * ease((view_y - 362) / 5) * ease((379 - view_y) / 5))
    alpha += (alpha**(3.5 + 2 * inner_gap) - alpha) * weight
    pixels[:, :, 3] = np.rint(alpha * 255).astype("uint8")
    return Image.fromarray(pixels, "RGBA")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    for pose in range(158, 168):
        name = f"BowJoined53_{pose}"
        strength = float(ease((pose - 157) / 5) * ease((168 - pose) / 6))
        with Image.open(base / f"{name}.png") as sprite:
            refined = refine(sprite, *rows[name], strength)
        refined.save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v62", "tracking-v63")
                    .replace("追従 v62", "追従 v63"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
