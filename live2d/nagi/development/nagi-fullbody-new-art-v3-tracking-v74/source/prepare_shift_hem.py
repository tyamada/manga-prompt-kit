"""Refine the free hem edge while preserving the sampled half-opacity outline."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v68/source"))
from prepare_shift_sleeve_hand import (
    ANCHOR, BACKGROUND, BACK_X, BACK_Y, LEFT, OUT_X, OUT_Y, X, Y, ease, forward,
    FORWARD_X, FORWARD_Y, grey, inputs, read_sprite,
)

RADIUS = 5
REGION = (226, 515, 272, 548)


def hem_band(x, y):
    outline = np.interp(x[0], (225, 229, 235, 243, 249, 252, 258, 267),
                       (527, 529, 532, 535, 537, 536, 537, 540))[None, :]
    return (ease((x - 226.7) / 1.6) * ease((267 - x) / 8)
            * ease((5.5 - abs(y - outline)) / 2.6)).astype(np.float32)


def skirt_density(cel):
    alpha = cel[..., 3]
    red = cel[..., 0] / np.maximum(alpha, .0001)
    cloth = ease((.68 - red) / .2) * ease(alpha / .13)
    # Let mixed samples on the cloth-to-skin boundary contribute to the
    # fit, while leaving the leg beyond the immediate edge intact.
    adjacent = cv2.dilate(cloth, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return np.maximum(cloth, .48 * adjacent * ease(alpha / .16))


def coverage_floor(alpha):
    minimum = np.maximum(alpha * .48, alpha - .18)
    return minimum


def fit(key, rendered):
    with Image.open(DEV / "nagi-fullbody-new-art-v3/art/shift-01.png") as source:
        resized = source.convert("RGBA").resize((600, 960), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (640, 960), (0, 0, 0, 0))
    canvas.paste(resized, (LEFT, 0))
    reference = np.asarray(canvas, dtype=np.float32) / 255
    alpha = reference[..., 3:4]
    target = reference[..., :3] * alpha + BACKGROUND * (1 - alpha)
    x0, y0, x1, y1 = REGION
    area = np.s_[y0:y1, x0:x1]
    weight = hem_band(OUT_X, OUT_Y)[area][..., None]
    source_weight = (hem_band(BACK_X, BACK_Y) * skirt_density(key))[..., None]
    rgb = key[..., :3].copy()
    initial = forward(rgb)[area]
    source_alpha = key[..., 3:4]
    alpha = source_alpha.copy()
    alpha_initial = forward(alpha[..., 0])[area][..., None]
    # Distribute the rendered residual to the four texture pixels sampled
    # at each screen point. Use OpenCV's 1/32-pixel interpolation grid.
    x = np.round(FORWARD_X[area] * 32) / 32
    y = np.round(FORWARD_Y[area] * 32) / 32
    left = np.floor(x).astype(np.int32)
    top = np.floor(y).astype(np.int32)
    u, v = x - left, y - top
    neighbors = (
        (top, left, (1-u)*(1-v)), (top, left+1, u*(1-v)),
        (top+1, left, (1-u)*v), (top+1, left+1, u*v),
    )
    # The remaining fringe comes from partial coverage in the sample of
    # the free hem edge. Preserve the outline in the rendered sampling grid.
    edge_gate = (hem_band(BACK_X, BACK_Y) * ease((245 - BACK_X) / 4)
                 * ease((.82 - source_alpha[..., 0]) / .17))[..., None]
    color = rgb / np.maximum(source_alpha, .0001)
    contrast = color - BACKGROUND
    bright_background = ease((.20 - np.max(abs(target[area] - BACKGROUND), axis=2)) / .16)[..., None]
    floor = coverage_floor(source_alpha)
    for _ in range(16):
        estimated = (rendered[area] + forward(color * alpha)[area] - initial
                     - BACKGROUND * (forward(alpha[..., 0])[area][..., None] - alpha_initial))
        residual = np.maximum(target[area] - estimated, 0) * weight * bright_background
        step = np.zeros_like(rgb)
        for row, col, coverage in neighbors:
            np.add.at(step, (row, col), residual * coverage[..., None])
        decrease = np.sum(step * contrast, axis=2, keepdims=True)
        alpha = np.maximum(floor, alpha + .55 * np.minimum(decrease, 0) * edge_gate)
    solid = alpha_initial >= .5
    while np.any(solid & (forward(alpha[..., 0])[area][..., None] < .5)):
        alpha = (alpha + source_alpha) / 2
    rgb = color * alpha
    for _ in range(75):
        estimated = (rendered[area] + forward(rgb)[area] - initial
                     - BACKGROUND * (forward(alpha[..., 0])[area][..., None] - alpha_initial))
        residual = (target[area] - estimated) * weight
        step = np.zeros_like(rgb)
        for row, col, coverage in neighbors:
            np.add.at(step, (row, col), residual * coverage[..., None])
        step -= .025 * (rgb - key[..., :3])
        rgb += .75 * step * source_weight
        np.clip(rgb, 0, alpha, out=rgb)
    return np.concatenate((rgb, alpha), axis=2) - key


def prepare(base, baseline, work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {int(keys[0]): (name, int(x), int(y))
                for name, x, y, _, *keys in csv.reader(stream)
                if name.startswith("Body") and y == "357" and len(keys) == 1}
    clip = np.memmap(baseline, mode="r", dtype=np.uint8, shape=(205, 960, 640, 3))
    key, _ = read_sprite(base, rows[ANCHOR])
    delta = fit(key, clip[30].astype(np.float32) / 255)
    key_gray = grey(key)
    for pose in range(ANCHOR - RADIUS + 1, ANCHOR + RADIUS):
        name, x, y = rows[pose]
        cel, (h, w) = read_sprite(base, rows[pose])
        if pose == ANCHOR:
            moved = delta
        else:
            flow = cv2.calcOpticalFlowFarneback(grey(cel), key_gray, None, .5, 3, 21, 3, 5, 1.2, 0)
            moved = cv2.remap(delta, X + flow[..., 0], Y + flow[..., 1], cv2.INTER_LINEAR)
            safety = ease((BACK_X - 226.7) / 2) * skirt_density(cel)
            moved *= safety[..., None]
        strength = float(ease(1 - abs(pose - ANCHOR) / RADIUS))
        patch = np.s_[y:y + h, x:x + w]
        with Image.open(base / f"{name}.png") as sprite:
            pixels = np.array(sprite.convert("RGBA"))
        changed = np.any(abs(moved[patch]) > .0001, axis=2)
        # A transported correction may land on a more opaque texel. Protect
        # those texels again after transport, before writing the sprite.
        added = cel[patch][changed] + strength * moved[patch][changed]
        old_alpha = cel[patch][changed, 3:4]
        alpha = np.clip(added[:, 3:4], coverage_floor(old_alpha), old_alpha)
        alpha = np.where(old_alpha < .82, alpha, old_alpha)
        rgb = added[:, :3] / np.maximum(alpha, .0001)
        pixels[changed] = np.rint(np.clip(np.column_stack((rgb, alpha)), 0, 1) * 255).astype("uint8")
        # Check the finished 8-bit texture, including neighboring cels
        # to which the correction has been transported.
        sample_region = np.s_[515:548, 226:272]
        original_alpha = np.rint(cel[patch][..., 3] * 255).astype("uint8")
        old_solid = forward(cel[..., 3])[sample_region] >= .5
        trial_alpha = cel[..., 3].copy()
        while True:
            trial_alpha[patch] = pixels[..., 3].astype(np.float32) / 255
            if np.array_equal(forward(trial_alpha)[sample_region] >= .5, old_solid):
                break
            pixels[..., 3] = (pixels[..., 3].astype(np.uint16) + original_alpha + 1) // 2
        Image.fromarray(pixels).save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v73", "tracking-v74")
                    .replace("追従 v73", "追従 v74"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.baseline, args.work)
