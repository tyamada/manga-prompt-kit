"""Taper the tip of the strand over the screen-left thinking brow."""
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


def taper(tile, closed, opened, angle, dx, dy):
    x0, y0, x1, y1 = BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    x = xx - dx
    y = yy - dy

    # The strand narrows toward the lower left in the registered original.
    root, tip = 123.6, 127.25
    progress = np.clip((y-root)/(tip-root), 0, 1)
    left = 298.6 - .6*progress
    right = 302.4 - 4.8*progress + .15*progress*(1-progress)
    coverage = np.clip(np.minimum(x-left, right-x)+.55, 0, 1)
    coverage *= ease((y-(root-1.2))/1.2) * np.clip(tip-y+.5, 0, 1)
    coverage *= 1 - ease((abs(angle)-8)/5)

    # Preserve the moving lid. Sample color from inside the same strand.
    eye_delta = np.max(abs(closed.astype(np.int16)-opened), axis=2)
    distance = cv2.distanceTransform((eye_delta <= 2).astype(np.uint8), cv2.DIST_L2, 5)
    coverage *= ease(distance[y0:y1, x0:x1])
    source_x = (300 + dx + (x-(left+right)*.5)*.4).astype(np.float32)
    source_y = (120.4 + dy + progress*1.75).astype(np.float32)
    rgb = cv2.remap(opened, source_x, source_y, cv2.INTER_LINEAR)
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
    java = source.read_text(encoding="utf-8").replace("tracking-v82", "tracking-v83")
    source.write_text(java.replace("追従 v82", "追従 v83"), encoding="utf-8")

    active = [(index, angle) for index, angle in plates if abs(angle) < 13]
    active_ids = {index for index, _ in active}
    for index, _ in plates:
        if index not in active_ids:
            name = f"ThinkBrowExtension{index}.png"
            copyfile(base / name, work / name)
    runtime = DEV / f"{TRACKING}82/runtime"
    preset = keys(runtime)["少し考える"]
    rows = [previous.row(**(preset | {"ParamAngleX": angle,
                                       "ParamEyeLOpen": openness, "ParamEyeROpen": openness}))
            for _, angle in active for openness in (0, 1)]
    frames = previous.preview_runtime.render(runtime, rows, work, classes, cubism, "v82-tip-plates")
    anchors = np.loadtxt(base / "turn-features.csv", delimiter=",")
    for j, (index, angle) in enumerate(active):
        dx = .9375 * np.interp(angle, anchors[:,0], anchors[:,5])
        dy = .9375 * np.interp(angle, anchors[:,0], anchors[:,6])
        name = f"ThinkBrowExtension{index}.png"
        with Image.open(base / name) as image:
            result = taper(image.convert("RGBA"), frames[2*j], frames[2*j+1], angle, dx, dy)
        result.save(work / name, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "classes", "cubism"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work, args.classes, args.cubism)
