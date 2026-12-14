"""Match rendered coverage along the free hem edge to the reference drawing."""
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


def fit_coverage(source_alpha, color, rendered, target, weight, area, neighbors):
    """Fit edge coverage against the RGB residual, one source texel at a time."""
    alpha = source_alpha.copy()
    sampled = forward(alpha[..., 0])[area].copy().ravel()
    solid = sampled >= .5
    residual = (target[area] - rendered[area]).reshape(-1, 3)
    near_background = ease((.25 - np.max(abs(target[area] - BACKGROUND), axis=2)) / .20)
    priority = (weight[..., 0] * (1 + 4 * near_background)).ravel()
    source_band = hem_band(BACK_X, BACK_Y)
    eligible = ((source_band > .08) & (BACK_X < 245) &
                (source_alpha[..., 0] > 0) & (source_alpha[..., 0] < .90))
    influence = {}
    for rows, cols, coverage in neighbors:
        for dest, (row, col, amount) in enumerate(zip(rows.ravel(), cols.ravel(),
                                                     coverage.ravel(), strict=True)):
            point = (row, col)
            if amount and eligible[point]:
                influence.setdefault(point, []).append((dest, amount))
    for _ in range(14):
        for (row, col), samples in influence.items():
            indices = np.array([dest for dest, _ in samples])
            fractions = np.array([amount for _, amount in samples])
            contrast = color[row, col] - BACKGROUND
            derivative = fractions[:, None] * contrast
            confidence = priority[indices, None]
            step = (np.sum(residual[indices] * derivative * confidence) /
                    (np.sum(derivative**2 * confidence) + .025))
            original = float(source_alpha[row, col, 0])
            current = float(alpha[row, col, 0])
            lower = max(0, original - .28) - current
            upper = min(1, original + .08) - current
            solid_samples = solid[indices]
            cut = (.5 - sampled[indices]) / fractions
            if solid_samples.any():
                lower = max(lower, min(0, np.max(cut[solid_samples]) + .002))
            if (~solid_samples).any():
                upper = min(upper, max(0, np.min(cut[~solid_samples]) - .002))
            step = float(np.clip(.75 * step, lower, upper))
            alpha[row, col, 0] += step
            sampled[indices] += fractions * step
            residual[indices] -= derivative * step
    return alpha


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
    color = rgb / np.maximum(source_alpha, .0001)
    alpha = fit_coverage(source_alpha, color, rendered, target, weight, area, neighbors)
    rgb = color * alpha
    for _ in range(62):
        estimated = (rendered[area] + forward(rgb)[area] - initial
                     - BACKGROUND * (forward(alpha[..., 0])[area][..., None] - alpha_initial))
        residual = (target[area] - estimated) * weight
        step = np.zeros_like(rgb)
        for row, col, coverage in neighbors:
            np.add.at(step, (row, col), residual * coverage[..., None])
        step -= .035 * (rgb - key[..., :3])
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
        alpha = np.clip(added[:, 3:4], np.maximum(0, old_alpha - .28), np.minimum(1, old_alpha + .08))
        alpha = np.where(old_alpha < .90, alpha, old_alpha)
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
            difference = pixels[..., 3].astype(np.int16) - original_alpha
            pixels[..., 3] = original_alpha + np.trunc(difference / 2).astype(np.int16)
        Image.fromarray(pixels).save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v74", "tracking-v75")
                    .replace("追従 v74", "追従 v75"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.baseline, args.work)
