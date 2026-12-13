"""Fit both shoulders in the returning bow to drawing 04."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import ease, inputs

# Camera coordinates and horizontal offsets measured at the contour.
ROWS = (227, 234, 241, 248, 253, 261, 270, 277, 283, 291, 297)
DISTANCE_LEFT = (0, 1, 4.5, 6, 5.8, 5.4, 5, 4, 3, 1, 0)
DISTANCE_RIGHT = (0, 1, 5.3, 7.2, 8, 7.5, 6.3, 5.8, 4, 1, 0)
SCALE = .9375


def fitted(source, left, top, exposure):
    pixels = np.array(source.convert("RGBA"))
    y, x = np.indices(pixels.shape[:2], dtype=np.float32)
    view_x, view_y = (x + left) * SCALE + 20, (y + top) * SCALE
    strength = ease((exposure - 169) / 5) * ease((179 - exposure) / 5)
    profile = []
    for control in (DISTANCE_LEFT, DISTANCE_RIGHT):
        amount = np.interp(view_y[:, 0], ROWS, control).astype(np.float32)
        profile.append(cv2.GaussianBlur(amount[:, None], (1, 9), 1.5).reshape(-1, 1))
    dx = (profile[1] * ease((view_x - 371) / 22)
          - profile[0] * ease((272 - view_x) / 22)) * np.float32(strength / SCALE)
    dx[(view_y < ROWS[0]) | (view_y >= ROWS[-1])] = 0

    rgba = pixels.astype(np.float32) / 255
    rgba[:, :, :3] *= rgba[:, :, 3:4]
    warped = cv2.remap(rgba, x + dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    warped[:, :, :3] /= np.maximum(warped[:, :, 3:4], 1e-8)
    changed = dx != 0
    pixels[changed] = np.rint(np.clip(warped[changed], 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(pixels, "RGBA")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    for pose in range(170, 179):
        name = f"BowJoined53_{pose}"
        with Image.open(base / f"{name}.png") as sprite:
            adjusted = fitted(sprite, *rows[name], pose)
        adjusted.save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v63", "tracking-v64")
                    .replace("追従 v63", "追従 v64"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
