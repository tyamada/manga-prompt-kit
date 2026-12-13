"""Register a single chest drawing through the last portion of the bow."""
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

SCALE = .9375
# Progress from the long bow-04 locks to the idle tips, and repair opacity.
RETURN = {178: (.09, .22), 179: (.18, .62), 180: (.36, 1.),
          181: (.70, 1.), 182: (.95, .86), 183: (1., .42), 184: (1., .13)}
BOX = (243, 275, 400, 400)


def raster(work, name, x, y):
    canvas = Image.new("RGBA", (640, 1024))
    with Image.open(work / f"{name}.png") as layer:
        canvas.paste(layer.convert("RGBA"), (x, y))
    return np.array(canvas)


def ribbon_bottom(image):
    patch = image[239:326, 286:360].astype(np.int16)
    teal = ((patch[:, :, 1] - patch[:, :, 0] > 34)
            & (patch[:, :, 2] - patch[:, :, 0] > 30))
    rows = np.flatnonzero(teal.sum(axis=1) >= 6)
    return float(rows[-1] + 239) * SCALE


def restore(frame, donor, progress, strength, reference_tip, idle_tip):
    x0, y0, x1, y1 = BOX
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    sx, sy = x * SCALE + 20, y * SCALE
    ribbon = ribbon_bottom(frame)
    idle_ribbon = ribbon_bottom(donor)
    tip = reference_tip + (idle_tip - reference_tip) * progress

    # Register the cloth below the ribbon, the ends of both locks, and the waist.
    current_rows = (ribbon - 4, tip, 364, 378)
    idle_rows = (idle_ribbon - 4, idle_tip, 362, 378)
    target_y = np.interp(sy[:, 0], current_rows, idle_rows).astype(np.float32)
    offset = cv2.GaussianBlur((target_y - sy[:, 0])[:, None], (1, 11), 2.2)
    guide_y = (sy + offset) / SCALE
    expand = .15 * (1 - progress) * ease((sy - ribbon + 8) / 21) * ease((365 - sy) / 21)
    guide_x = (sx + (sx - 322) * expand - 20) / SCALE

    rgba = donor.astype(np.float32) / 255
    rgba[:, :, :3] *= rgba[:, :, 3:4]
    warped = cv2.remap(rgba, guide_x.astype(np.float32), guide_y.astype(np.float32),
                       cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    patch = frame[y0:y1, x0:x1]
    donor_rgb = warped[:, :, :3] / np.maximum(warped[:, :, 3:4], 1e-8)
    rgb = patch[:, :, :3].astype(np.float32) / 255
    edge = (ease((sx - 253) / 14) * ease((391 - sx) / 15) *
            ease((sy - ribbon + 1) / 13) * ease((371 - sy) / 9))
    support = ease((warped[:, :, 3] - .85) / .13) * ease((patch[:, :, 3] - 203) / 49)
    mix = (strength * edge * support)[:, :, None]
    patch[:, :, :3] = np.rint(np.clip(rgb + mix * (donor_rgb - rgb), 0, 1) * 255).astype("uint8")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    idle = raster(base, "Body0000", *rows["Body0000"])
    # End positions of the long front locks in the registered original art.
    reference_tip, idle_tip = 363, 331
    for pose, (progress, strength) in RETURN.items():
        name = f"BowJoined53_{pose}"
        x, y = rows[name]
        frame = raster(base, name, x, y)
        restore(frame, idle, progress, strength, reference_tip, idle_tip)
        with Image.open(base / f"{name}.png") as original:
            box = (x, y, x + original.width, y + original.height)
        Image.fromarray(frame, "RGBA").crop(box).save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v64", "tracking-v65")
                    .replace("追従 v64", "追従 v65"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
