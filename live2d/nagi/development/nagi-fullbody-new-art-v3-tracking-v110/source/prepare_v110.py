"""Fit the separated fingertips and the hair under the elbow to the 0.77 s drawing."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v107/source"))
from prepare_v107 import ART, SCALE, ease, inputs

CENTER = 23
WEIGHT = {20: .48, 21: .62, 22: .85, 23: 1., 24: .91, 25: 1., 26: .66}
HAIR_SHIFT = {20: -3., 21: -2., 22: -1., 23: 0., 24: 1., 25: 2., 26: 1.}


def reference_rgba(rgb):
    background = np.median(rgb[:, :15], axis=1, keepdims=True)
    distance = np.max(np.abs(rgb - background), axis=2)
    alpha = np.clip((distance * 255 - 7) / 42, 0, 1)
    premultiplied = np.clip(rgb - background * (1 - alpha[..., None]), 0, alpha[..., None])
    return np.dstack((premultiplied, alpha)).astype(np.float32)


def signed_distance(alpha):
    mask = (alpha >= .5).astype(np.uint8)
    inside = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    outside = cv2.distanceTransform(1-mask, cv2.DIST_L2, 5)
    return inside-outside


def fit(cel, origin, target, frame):
    y, x = np.mgrid[:cel.shape[0], :cel.shape[1]].astype(np.float32)
    render_x, render_y = (x + origin[0]) * SCALE + 20, (y + origin[1]) * SCALE
    sample_x = render_x - HAIR_SHIFT[frame]
    art = cv2.remap(target, sample_x, render_y, cv2.INTER_LINEAR)
    hair = ease((sample_x-193)/8)*ease((241-sample_x)/10)
    hair *= ease((render_y-350)/11)*ease((429-render_y)/10)
    light_material = ease((cel[..., 1]-.55)/.21)*ease((cel[..., 3]-.75)/.23)
    hair *= 1-light_material*(1-ease((render_y-371)/10))
    weight = hair * WEIGHT[frame]

    original_alpha, art_alpha = cel[..., 3], art[..., 3]
    blended = signed_distance(original_alpha)*(1-weight) + signed_distance(art_alpha)*weight
    contour = np.clip(.5 + blended*.65, 0, 1)
    # Choose a single contour through the transition. Blending opacity alone
    # would expose two partially visible hair tips.
    edge_mix = ease(weight/.17)
    alpha = original_alpha + (contour-original_alpha)*edge_mix
    art_rgb = np.divide(art[..., :3], art_alpha[..., None], out=np.zeros_like(art[..., :3]),
                        where=art_alpha[..., None]>0)
    tint = weight*art_alpha
    tint = np.maximum(tint, ease((.55-original_alpha)/.4)*art_alpha*edge_mix)
    rgb = cel[..., :3] + (art_rgb-cel[..., :3])*tint[..., None]
    result = np.dstack((rgb, alpha))
    if frame == CENTER:
        # Only the authored reference time uses the reference's finger
        # silhouettes. Adjacent poses retain their own moving fingers.
        fingers = ease((sample_x-152)/8)*ease((205-sample_x)/10)
        fingers *= ease((render_y-336)/9)*ease((378-render_y)/7)
        original = np.dstack((result[..., :3]*result[..., 3:],result[..., 3]))
        merged = original+(art-original)*fingers[..., None]
        alpha = merged[..., 3:]
        rgb = np.divide(merged[..., :3], alpha, out=np.zeros_like(merged[..., :3]), where=alpha>0)
        result = np.where(fingers[..., None]>0, np.dstack((rgb, alpha)), result)
    return result

def prepare(base, artwork, work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    with (base / "turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for name in [*inputs(base), ART, "ThinkBrow.png", "bow-ear-offsets.csv", "bow-lid-ink.csv",
                 *(f"{part}{i}.png" for part in ("ThinkSkin", "ThinkBrowExtension") for i in indices)]:
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v107", "tracking-v110")
                    .replace("追従 v107", "追従 v110"), encoding="utf-8")
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        origins = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    target = reference_rgba(np.asarray(Image.open(artwork).convert("RGB"), dtype=np.float32) / 255)
    for k in WEIGHT:
        # At motion frame 5, the first artwork cel is number 73.
        name = f"ExplainJoined47_{k+68:03}"
        origin = origins[name]
        file = work / f"{name}.png"
        cel = np.asarray(Image.open(base / file.name).convert("RGBA"), dtype=np.float32) / 255
        revised = fit(cel, origin, target, k)
        Image.fromarray(np.rint(revised * 255).astype(np.uint8)).save(file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "artwork", "work"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.base, args.artwork, args.work)
