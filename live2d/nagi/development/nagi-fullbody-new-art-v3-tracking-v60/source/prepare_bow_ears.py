"""Remove ear remnants in bow cels and align the tracked ear meshes to drawing 03."""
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
from prepare_v19 import inputs

# Exposure, left and right vertical adjustments in source pixels, height factor.
# The original bow-03 ear centers are about (272, 229) and (371, 228).
GUIDES = (
    (146, 0, 0, 1), (149, -2, -2, .98), (151, -6, -6, .93),
    (153, -11, -11, .88), (156, -16, -14, .82), (160, -17, -17, .80),
    (162, -16, -18, .80), (165, -16, -17, .82), (168, -14, -15, .86),
    (171, -10, -10, .91), (173, -4, -5, .96), (176, 0, 0, 1),
)


def remove_fragment(image, left, top, center_x, center_y):
    x0, x1 = round(center_x) - 7 - left, round(center_x) + 8 - left
    y0, y1 = round(center_y) - 17 - top, round(center_y) + 16 - top
    patch = image[y0:y1, x0:x1]
    rgb = patch[:, :, :3].astype(np.int16)
    warm = ((rgb[:, :, 0] > 75) & (rgb[:, :, 0] - rgb[:, :, 2] > 1)
            & (rgb[:, :, 1] - rgb[:, :, 2] > -8) & (patch[:, :, 3] > 200))
    if not warm.any():
        return
    mark = cv2.dilate(warm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    corrected = cv2.inpaint(patch[:, :, :3].copy(), mark, 3, cv2.INPAINT_TELEA)
    patch[:, :, :3][mark != 0] = corrected[mark != 0]


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    placements = np.loadtxt(base / "placements.csv", delimiter=",")
    original_keys = np.loadtxt(base / "ear-keys.csv", delimiter=",")
    neutral = original_keys[original_keys[:, 0] == 0][0, [1, 2, 6, 7]]
    guides = np.array(GUIDES)
    exposures = np.arange(146, 177)
    adjustments = np.column_stack([np.interp(exposures, guides[:, 0], guides[:, col])
                                   for col in (1, 2, 3)])
    with (work / "bow-ear-offsets.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows((int(i), *values) for i, values in zip(exposures, adjustments))
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    for pose, (dy_r, dy_l, _) in zip(exposures, adjustments):
        if pose <= 151 or pose >= 174:
            continue
        name = f"BowJoined53_{pose}"
        left, top = rows[name]
        with Image.open(base / f"{name}.png") as sprite:
            pixels = np.array(sprite.convert("RGBA"))
        x_r, y_r, x_l, y_l = neutral + placements[pose, :4] - placements[0, :4]
        remove_fragment(pixels, left, top, x_r - 1, y_r + dy_r)
        remove_fragment(pixels, left, top, x_l, y_l + dy_l)
        Image.fromarray(pixels, "RGBA").save(work / f"{name}.png", optimize=True)

    java = work / "TrackingModel.java"
    source = java.read_text(encoding="utf-8").replace("tracking-v59", "tracking-v60")
    source = source.replace("追従 v59", "追従 v60")
    marker = 'var shapes=csv("ear-keys.csv");'
    if source.count(marker) != 1:
        raise ValueError("Cannot locate the ear rig")
    source = source.replace(marker, marker + '\n        var bowEarOffsets=new HashMap<Integer,double[]>();\n'
                            '        for(var row:csv("bow-ear-offsets.csv"))bowEarOffsets.put((int)row[0],row);')
    marker = """                xy[j]+=pose[col]-neutral[col];
                xy[j+1]+=pose[col+1]-neutral[col+1];
"""
    if source.count(marker) != 1:
        raise ValueError("Cannot locate the ear placement deformer")
    source = source.replace(marker, """                var bow=bowEarOffsets.get((int)k);
                if(bow!=null){
                    float originY=(float)lookup.get(0f)[shapeCol+1];
                    xy[j+1]=originY+(xy[j+1]-originY)*(float)bow[3]+(float)bow[1+col/2];
                    if(side.equals("R"))xy[j]-=.8f*(1-(float)bow[3])/.20f;
                }
""" + marker)
    java.write_text(source, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
