"""Match the two inner sleeve-to-skirt gaps to the full-body drawings."""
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

WIDTH, HEIGHT = 640, 646
Y, X = np.indices((HEIGHT, WIDTH), dtype=np.float32)
SCREEN_X, SCREEN_Y = X * .9375 + 20, Y * .9375
BACKGROUND = np.array((244, 245, 248), dtype=np.float32) / 255
ANCHORS = (
    (197, "shift-01", (250, 243, 235, 228, 223, 222)),
    (210, "shift-02", (368, 374, 381, 389, 394, 398)),
)
RADIUS = 6


def read_sprite(base, row):
    name, x, y = row
    with Image.open(base / f"{name}.png") as sprite:
        rgba = np.asarray(sprite.convert("RGBA"), dtype=np.float32) / 255
    rgba[..., :3] *= rgba[..., 3:4]
    cel = np.zeros((HEIGHT, WIDTH, 4), dtype=np.float32)
    h, w = rgba.shape[:2]
    cel[y:y + h, x:x + w] = rgba
    return cel, rgba.shape[:2]


def grey(cel):
    rgb = cel[..., :3] + BACKGROUND * (1 - cel[..., 3:4])
    return cv2.cvtColor(np.rint(rgb * 255).astype("uint8"), cv2.COLOR_RGB2GRAY)


def correction(key, reference, rendered, weight):
    composite = reference[..., :3] + BACKGROUND * (1 - reference[..., 3:4])
    # Bring Core's sampled edge back into the source image coordinates.
    measured = cv2.remap(rendered.astype(np.float32) / 255, SCREEN_X, SCREEN_Y,
                         cv2.INTER_LINEAR)
    error = composite - measured
    alpha = key[..., 3:4]
    nearby = cv2.GaussianBlur(key, (0, 0), 1.25)
    color = nearby[..., :3] / np.maximum(nearby[..., 3:4], .001)
    contrast = color - BACKGROUND
    density = np.sum(error * contrast, axis=2, keepdims=True) / np.maximum(
        np.sum(contrast**2, axis=2, keepdims=True), .09)
    edge = (1 - ease((nearby[..., 3:4] - .93) / .07)) * ease(nearby[..., 3:4] / .19)
    opacity_change = np.clip(density, -.28, .28) * edge
    opacity_change = np.clip(opacity_change, -alpha, 1 - alpha)
    rgb_change = color * opacity_change + (error - contrast * opacity_change) * alpha**2
    return np.concatenate((rgb_change, opacity_change), axis=2) * weight[..., None]


def prepare(base, baseline_render, work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {int(keys[0]): (name, int(x), int(y))
                for name, x, y, _, *keys in csv.reader(stream)
                if name.startswith("Body") and y == "357" and len(keys) == 1}
    rendered = np.memmap(baseline_render, mode="r", dtype=np.uint8, shape=(205, 960, 640, 3))
    for (anchor, source, centers), frame in zip(ANCHORS, (30, 56), strict=True):
        key, _ = read_sprite(base, rows[anchor])
        with Image.open(DEV / f"nagi-fullbody-new-art-v3/art/{source}.png") as artwork:
            reference = np.asarray(artwork.convert("RGBA"), dtype=np.float32)[:HEIGHT] / 255
        reference[..., :3] *= reference[..., 3:4]
        center = np.interp(SCREEN_Y[:, 0], (408, 430, 453, 474, 493, 515),
                           centers).astype(np.float32)[:, None]
        weight = (ease((9 - abs(SCREEN_X - center)) / 4)
                  * ease((SCREEN_Y - 405) / 15) * ease((524 - SCREEN_Y) / 13))
        delta = correction(key, reference, rendered[frame], weight)
        key_gray = grey(key)
        for pose in range(anchor - RADIUS + 1, anchor + RADIUS):
            row = rows[pose]
            cel, (h, w) = read_sprite(base, row)
            if pose != anchor:
                flow = cv2.calcOpticalFlowFarneback(grey(cel), key_gray, None,
                                                    .5, 3, 21, 3, 5, 1.2, 0)
                moved = cv2.remap(delta, X + flow[..., 0], Y + flow[..., 1], cv2.INTER_LINEAR)
            else:
                moved = delta
            strength = float(ease(1 - abs(pose - anchor) / RADIUS))
            name, x, y = row
            patch = np.s_[y:y + h, x:x + w]
            with Image.open(base / f"{name}.png") as sprite:
                pixels = np.array(sprite.convert("RGBA"))
            changed = np.any(abs(moved[patch]) > .0001, axis=2)
            added = np.clip(cel[patch][changed] + strength * moved[patch][changed], 0, 1)
            alpha = added[:, 3:4]
            rgb = np.divide(added[:, :3], alpha, out=np.zeros_like(added[:, :3]), where=alpha > 0)
            pixels[changed] = np.rint(np.clip(np.column_stack((rgb, alpha)), 0, 1) * 255).astype("uint8")
            Image.fromarray(pixels).save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v66", "tracking-v67")
                    .replace("追従 v66", "追従 v67"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("baseline_render", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.baseline_render, args.work)
