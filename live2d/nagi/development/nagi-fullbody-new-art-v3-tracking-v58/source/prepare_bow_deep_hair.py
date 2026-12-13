"""Refine the right rear-hair strands at the deepest bow pose."""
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
    weight = (strength * ease((view_x - 386) / 10) * ease((view_y - 324) / 15)
              * ease((424 - view_y) / 12) * (1 - ease((alpha - .42) / .5)))
    alpha += (alpha**3.5 - alpha) * weight
    pixels[:, :, 3] = np.rint(alpha * 255).astype("uint8")
    return Image.fromarray(pixels, "RGBA")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v57", "tracking-v58")
                    .replace("追従 v57", "追従 v58"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
