"""Fit the screen-right bow shoulder and upper sleeve to drawings 01 and 02."""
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

# Fixed-camera Y and measured horizontal contour offsets in 640 x 960 pixels.
# The ends taper before the hair above the shoulder and the old seam below.
ROWS = (177, 190, 200, 212, 224, 232, 240, 250, 260, 272, 284, 296, 306, 316, 327)
POSE_01 = (0, 3, 7, 8, 10, 12, 15, 14, 13, 13, 9, 7, 5, 2, 0)
POSE_02 = (0, 1, 4, 5, 8, 10, 12, 12, 11, 9, 7, 5, 3, 1, 0)
SCALE = 0.9375


def fit_sleeve(source, left, top, exposure):
    pixels = np.array(source.convert("RGBA"))
    y, x = np.indices(pixels.shape[:2], dtype=np.float32)
    view_x = (x + left) * SCALE + 20
    view_y = (y + top) * SCALE
    progress = ease((exposure - 138) / (149 - 138))
    weight = ease((exposure - 131) / 7) * ease((158 - exposure) / 9)
    profile = (1 - progress) * np.asarray(POSE_01) + progress * np.asarray(POSE_02)
    shift = np.interp(view_y[:, 0], ROWS, profile).astype(np.float32)
    shift = cv2.GaussianBlur(shift[:, None], (1, 9), 1.5).reshape(-1, 1)
    dx = shift * ease((view_x - 344) / 42) * np.float32(weight / SCALE)
    dx[(view_y < ROWS[0]) | (view_y >= ROWS[-1])] = 0

    # Premultiply for resampling so the moving silhouette retains its edge color.
    rgba = pixels.astype(np.float32) / 255
    rgba[:, :, :3] *= rgba[:, :, 3:4]
    warped = cv2.remap(rgba, x + dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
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
        name = f"BowJoined53_{exposure}"
        path = work / f"{name}.png"
        with Image.open(base / path.name) as source:
            fit_sleeve(source, *rows[name], exposure).save(path, optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v53", "tracking-v54")
                    .replace("追従 v53", "追従 v54"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
