"""Fit the bow hair-tip outline and restore one sleeve-shadow drawing on the rise."""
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
TIP_CELS = {172: .18, 173: .66, 174: 1., 175: .65, 176: .20}
SHADE_CELS = {178: .18, 179: .58, 180: 1., 181: 1., 182: 1., 183: 1., 184: .95, 185: .48}


def raster(base, row):
    name, x, y, *_ = row
    canvas = Image.new("RGBA", (640, 1024))
    with Image.open(base / f"{name}.png") as sprite:
        canvas.paste(sprite.convert("RGBA"), (x, y))
    return np.array(canvas)


def premultiply(image):
    rgba = image.astype(np.float32) / 255
    rgba[:, :, :3] *= rgba[:, :, 3:4]
    return rgba


def straighten(rgba):
    rgb = rgba[:, :, :3] / np.maximum(rgba[:, :, 3:4], 1e-8)
    return np.rint(np.clip(np.dstack((rgb, rgba[:, :, 3])), 0, 1) * 255).astype("uint8")


def fit_tip(frame, reference, amount):
    ys, xs = np.s_[328:465], np.s_[190:273]
    source, art = frame[ys, xs], reference[ys, xs]
    y, x = np.mgrid[ys, xs].astype(np.float32)
    camera_x, camera_y = x * SCALE + 20, y * SCALE
    weight = (ease((camera_y - 309) / 26) * ease((431 - camera_y) / 16)
              * ease((257 - camera_x) / 12))
    source_luma = source[:, :, :3].mean(axis=2)
    art_luma = art[:, :, :3].mean(axis=2)
    both_hair_or_clear = ((source_luma < 145) | (source[:, :, 3] < 32)) & (
        (art_luma < 145) | (art[:, :, 3] < 32))
    strength = (amount * weight * both_hair_or_clear)[:, :, None]
    rgba = premultiply(source)
    rgba += (premultiply(art) - rgba) * strength
    changed = strength[:, :, 0] > 0
    revised = straighten(rgba)
    # The export makes the low-alpha tails read wider than the original. Keep
    # the opaque strokes and tighten the translucent fringe in the same patch.
    alpha = rgba[:, :, 3]
    alpha += (alpha**3.8 - alpha) * strength[:, :, 0]
    revised[:, :, 3] = np.rint(alpha * 255).astype("uint8")
    source[changed] = revised[changed]


def sleeve_axes(image, left, right):
    """Get the inner and outer boundaries of the light fabric on each row."""
    x0, x1 = left, right
    y0, y1 = 213, 489
    patch = image[y0:y1, x0:x1]
    light = (patch[:, :, :3].mean(axis=2) > 153) & (patch[:, :, 3] > 220)
    mask = cv2.morphologyEx(light.astype("uint8"), cv2.MORPH_CLOSE, np.ones((1, 5), "uint8"))
    y, low, high = [], [], []
    for i, row in enumerate(mask):
        visible = np.flatnonzero(row)
        groups = np.split(visible, np.flatnonzero(np.diff(visible) > 1) + 1)
        largest = max(groups, key=len)
        if len(largest) >= 13:
            y.append(i + y0)
            low.append(largest[0] + x0)
            high.append(largest[-1] + x0)
    samples = np.arange(y0, y1)
    smooth = lambda values: cv2.GaussianBlur(np.interp(samples, y, values)[:, None],
                                              (1, 19), 4).astype(np.float32)[:, 0]
    return smooth(low), smooth(high), y[0]


def restore_shade(frame, donor, amount):
    y0, y1 = 213, 489
    texture = premultiply(donor)
    for side, (left, right, boundary) in enumerate(((191, 281, 271), (355, 457, 371))):
        target_low, target_high, start = sleeve_axes(frame, left, right)
        guide_low, guide_high, guide_start = sleeve_axes(donor, left, right)
        # The outline stays fixed. Align the donor's outer sleeve edge and the shoulder
        # height so only one set of sleeve and hair shades occupies the interior.
        x0, x1 = (189, 295) if side == 0 else (345, 459)
        y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dy = np.clip(start - guide_start, -7, 13)
        guide_y = y - dy * (1 - ease((y - 246) / 179))
        sample = np.arange(y0, y1)
        lo = np.interp(guide_y[:, 0], sample, guide_low).astype(np.float32)[:, None]
        hi = np.interp(guide_y[:, 0], sample, guide_high).astype(np.float32)[:, None]
        displacement = (lo - target_low[:, None]) if side == 0 else (hi - target_high[:, None])
        displacement = cv2.GaussianBlur(np.clip(displacement, -17, 17), (1, 51), 12)
        guide_x = x + displacement
        remap = cv2.remap(texture, guide_x.astype(np.float32), guide_y.astype(np.float32),
                          cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        patch = frame[y0:y1, x0:x1]
        margin = cv2.distanceTransform((patch[:, :, 3] >= 230).astype("uint8"), cv2.DIST_L2, 3)
        inside = ease((boundary - x) / 15) if side == 0 else ease((x - boundary) / 15)
        strength = (amount * inside * ease((y - 218) / 22) * ease((481 - y) / 24)
                    * ease((margin - 1) / 4) * ease((remap[:, :, 3] - .76) / .21))
        rgb = remap[:, :, :3] / np.maximum(remap[:, :, 3:4], 1e-8)
        patch[:, :, :3] = np.rint(np.clip(patch[:, :, :3] / 255
                                         + strength[:, :, None] * (rgb - patch[:, :, :3] / 255),
                                         0, 1) * 255).astype("uint8")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (name, int(x), int(y), int(order))
                for name, x, y, order, *_ in csv.reader(stream)}
    idle = raster(base, rows["Body0000"])
    with Image.open(DEV / "nagi-fullbody-new-art-v3/art/bow-04.png") as source:
        art = np.array(source.convert("RGBA"))
    for pose in sorted(TIP_CELS.keys() | SHADE_CELS.keys()):
        name = f"BowJoined53_{pose}"
        row = rows[name]
        rgba = raster(base, row)
        if pose in TIP_CELS:
            fit_tip(rgba, art, TIP_CELS[pose])
        if pose in SHADE_CELS:
            restore_shade(rgba, idle, SHADE_CELS[pose])
        with Image.open(base / f"{name}.png") as original:
            x, y = row[1:3]
            box = (x, y, x + original.width, y + original.height)
        Image.fromarray(rgba, "RGBA").crop(box).save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v56", "tracking-v57")
                    .replace("追従 v56", "追従 v57"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
