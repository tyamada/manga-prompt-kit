"""Fit the bow's screen-left shoulder and upper sleeve to drawings 01 and 02."""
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

# Fixed-camera Y and the measured excess width in the 640 x 960 image.
ROWS = (175, 188, 200, 212, 224, 232, 241, 253, 265, 277, 287, 299, 311, 321, 329)
POSE_01 = (0, 3, 6, 8, 10, 11, 12, 12, 12, 10, 8, 6, 5, 3, 0)
POSE_02 = (0, 1, 3, 5, 6, 8, 9, 9, 9, 7, 5, 4, 4, 2.5, 0)
SCALE = .9375


def fit_sleeve(source, left, top, exposure):
    pixels = np.array(source.convert("RGBA"))
    y, x = np.indices(pixels.shape[:2], dtype=np.float32)
    view_x, view_y = (x + left) * SCALE + 20, (y + top) * SCALE
    progress = ease((exposure - 138) / 11)
    weight = ease((exposure - 131) / 7) * ease((158 - exposure) / 9)
    profile = (1 - progress) * np.asarray(POSE_01) + progress * np.asarray(POSE_02)
    shift = np.interp(view_y[:, 0], ROWS, profile).astype(np.float32)
    shift = cv2.GaussianBlur(shift[:, None], (1, 9), 1.5).reshape(-1, 1)
    inner_limit = 272 + 13 * ease((view_y - 197) / 26)
    dx = shift * ease((inner_limit - view_x) / (inner_limit - 253)) * np.float32(weight / SCALE)
    dx[(view_y < ROWS[0]) | (view_y >= ROWS[-1])] = 0

    # Transform the color and alpha together to keep the sleeve and hair edges intact.
    rgba = pixels.astype(np.float32) / 255
    rgba[:, :, :3] *= rgba[:, :, 3:4]
    warped = cv2.remap(rgba, x - dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    warped[:, :, :3] /= np.maximum(warped[:, :, 3:4], 1e-8)
    changed = dx > 0
    pixels[changed] = np.rint(np.clip(warped[changed], 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(pixels, "RGBA")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    for exposure in range(132, 158):
        name = f"BowJoined53_{exposure}.png"
        with Image.open(base / name) as source:
            fitted = fit_sleeve(source, *rows[Path(name).stem], exposure)
        fitted.save(work / name, optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v58", "tracking-v59")
                    .replace("追従 v58", "追従 v59"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
