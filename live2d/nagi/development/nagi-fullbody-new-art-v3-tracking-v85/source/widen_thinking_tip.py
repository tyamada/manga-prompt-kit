"""Widen the lower part of the strand over the screen-left thinking brow."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v82/source"))
from smooth_brow_fringe import BOX, TRACKING, ease, inputs, keys, previous


def widen_tip(tile, eye_frames, angle, dx, dy):
    x0, y0, x1, y1 = BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    x = xx - dx
    y = yy - dy
    root, tip = 124., 129.1
    progress = np.clip((y-root)/(tip-root), 0, 1)
    center = 299.8 - 2.5*progress
    half_width = .95*(1-progress) + .35*progress
    # Round out the narrow section below the brow while keeping the endpoint.
    widening = ease((y-125.2)/.7) * ease((127.5-y)/1.15)
    center -= .1*widening
    half_width += .5*widening
    coverage = np.clip(half_width-abs(x-center)+.55, 0, 1)
    coverage *= ease((y-123.2)/1.1) * np.clip(tip-y+.5, 0, 1)
    coverage *= 1 - ease((abs(angle)-8)/5)

    # The tip may extend over skin that shades differently during a blink.
    # Keep it off the lid line in the open, half-open, and closed drawings.
    closed, half, opened = eye_frames[:, y0:y1, x0:x1]
    delta = np.maximum(np.max(abs(closed.astype(np.int16)-opened), axis=2),
                       np.max(abs(half.astype(np.int16)-opened), axis=2))
    darkest = np.minimum.reduce([frame.max(axis=2) for frame in (closed, half, opened)])
    allowed = (delta <= 2) | (darkest > 135)
    coverage *= ease(cv2.distanceTransform(allowed.astype(np.uint8), cv2.DIST_L2, 5))
    source_x = (300 + dx + (x-center)*.3).astype(np.float32)
    source_y = (121 + dy + 1.25*progress).astype(np.float32)
    rgb = cv2.remap(eye_frames[2], source_x, source_y, cv2.INTER_LINEAR)
    patch = Image.fromarray(np.dstack((rgb, np.rint(255*coverage).astype(np.uint8))))
    return Image.alpha_composite(tile, patch)


def prepare(base, work, classes, cubism):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    with (base / "turn-plates.csv").open(newline="", encoding="ascii") as stream:
        plates = [(index, float(angle)) for index, angle in csv.reader(stream)]
    for name in [*inputs(base), "ThinkBrow.png", "bow-ear-offsets.csv", "bow-lid-ink.csv",
                 *(f"ThinkSkin{index}.png" for index, _ in plates)]:
        copyfile(base / name, work / name)
    source = work / "TrackingModel.java"
    java = source.read_text(encoding="utf-8").replace("tracking-v83", "tracking-v85")
    source.write_text(java.replace("追従 v83", "追従 v85"), encoding="utf-8")

    active = [(index, angle) for index, angle in plates if abs(angle) < 13]
    active_ids = {index for index, _ in active}
    for index, _ in plates:
        if index not in active_ids:
            name = f"ThinkBrowExtension{index}.png"
            copyfile(base / name, work / name)
    runtime = DEV / f"{TRACKING}83/runtime"
    preset = keys(runtime)["少し考える"]
    rows = [previous.row(**(preset | {"ParamAngleX": angle,
                                       "ParamEyeLOpen": openness, "ParamEyeROpen": openness}))
            for _, angle in active for openness in (0, .5, 1)]
    frames = previous.preview_runtime.render(runtime, rows, work, classes, cubism, "v83-tip-plates")
    anchors = np.loadtxt(base / "turn-features.csv", delimiter=",")
    for j, (index, angle) in enumerate(active):
        dx = .9375 * np.interp(angle, anchors[:,0], anchors[:,5])
        dy = .9375 * np.interp(angle, anchors[:,0], anchors[:,6])
        name = f"ThinkBrowExtension{index}.png"
        with Image.open(base / name) as image:
            result = widen_tip(image.convert("RGBA"), frames[3*j:3*j+3], angle, dx, dy)
        result.save(work / name, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "classes", "cubism"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work, args.classes, args.cubism)
