"""Align the screen-left thinking eyebrow and foreground hair in the skin gaps."""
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
sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import TRACKING, keys, previous

BOX = (272, 115, 326, 128)
TURN_ORIGIN = (207, 39)


def ease(x):
    t = np.clip(x, 0, 1)
    return t*t*(3-2*t)


def warp_tile(before, opened, source, head, angle, dx, dy):
    x0, y0, x1, y1 = BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    x = xx - dx
    y = yy - dy
    magnitude = 1 - .6 * ease((abs(angle)-8)/8)
    distance = np.interp(x, (282, 287, 293, 298, 304, 310, 318, 322),
                         (0, 0, 3.7, 3.7, 2.35, 2.35, 0, 0)).astype(np.float32)
    vertical = ease((y-115)/4) * ease((128-y)/4)
    local = magnitude * vertical
    sample_x = (xx + distance * local).astype(np.float32)
    sample_y = (yy - .55 * local * ease((306-x)/9)).astype(np.float32)
    rgb = cv2.remap(before, sample_x, sample_y, cv2.INTER_LINEAR)
    # The correction stays on opaque head art and clear of the moving eyelid.
    head_alpha = np.zeros(before.shape[:2], dtype=np.uint8)
    hx, hy = TURN_ORIGIN
    head_alpha[hy:hy+head.shape[0], hx:hx+head.shape[1]] = head
    opaque = cv2.remap(head_alpha, sample_x, sample_y, cv2.INTER_LINEAR) >= 250
    also_opaque = head_alpha[y0:y1, x0:x1] >= 250
    changed_eye = np.max(abs(before.astype(np.int16) - opened), axis=2) > 2
    eye_guard = cv2.dilate(changed_eye.astype(np.uint8), np.ones((3,3), np.uint8))
    paint_allowed = ~(eye_guard[y0:y1,x0:x1].astype(bool) |
                      (cv2.remap(eye_guard, sample_x, sample_y, cv2.INTER_LINEAR) > 0))
    coverage = ease(distance * local * 5) * opaque * also_opaque * paint_allowed
    patch = Image.fromarray(np.dstack((rgb, np.rint(coverage*255).astype(np.uint8))))
    return Image.alpha_composite(source, patch)


def prepare(base, work, classes, cubism):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    with (base / "turn-plates.csv").open(newline="", encoding="ascii") as stream:
        plates = [(index,float(angle)) for index, angle in csv.reader(stream)]
    assets = [f"ThinkSkin{index}.png" for index,_ in plates]
    for name in [*inputs(base), *assets, "ThinkBrow.png", "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    source = work / "TrackingModel.java"
    source.write_text(source.read_text(encoding="utf-8").replace("tracking-v80", "tracking-v81")
                      .replace("追従 v80", "追従 v81"), encoding="utf-8")

    runtime = DEV / f"{TRACKING}80/runtime"
    preset = keys(runtime)["少し考える"]
    rows = [previous.row(**(preset | {"ParamAngleX": angle,
                                       "ParamEyeLOpen": openness, "ParamEyeROpen": openness}))
            for _,angle in plates for openness in (0, 1)]
    frames = previous.preview_runtime.render(runtime, rows, work, classes, cubism, "v80-reference-plates")
    anchors = np.loadtxt(base / "turn-features.csv", delimiter=",")
    for j,(index,angle) in enumerate(plates):
        dx = .9375 * np.interp(angle, anchors[:,0], anchors[:,5])
        dy = .9375 * np.interp(angle, anchors[:,0], anchors[:,6])
        name = f"ThinkBrowExtension{index}.png"
        with Image.open(base / name) as image, Image.open(base / f"TurnHead{index}.png") as head:
            head_a = np.asarray(head.convert("RGBA"))[...,3]
            result = warp_tile(frames[2*j], frames[2*j+1], image.convert("RGBA"), head_a, angle, dx, dy)
        result.save(work / name, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "classes", "cubism"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work, args.classes, args.cubism)
