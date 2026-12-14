"""Fit the reference colors across the full hem and its background-facing edge."""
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
REGION = (226, 515, 407, 555)


def hem_band(x, y):
    outline = np.interp(x[0], (225, 229, 235, 243, 249, 252, 258, 267),
                       (527, 529, 532, 535, 537, 536, 537, 540))[None, :]
    return (ease((x - 226.7) / 1.6) * ease((267 - x) / 8)
            * ease((5.5 - abs(y - outline)) / 2.6)).astype(np.float32)


def full_hem_band(reference):
    area = reference[514:556, 226:414]
    red, green, blue = np.moveaxis(area, -1, 0)
    cloth = (red < 135) & (blue > red + 4) & (green < 140)
    rows = np.arange(514, 556)[:, None]
    edge = np.max(np.where(cloth, rows, -1), axis=0)
    band = np.zeros(reference.shape[:2], dtype=bool)
    band[510:560, 226:414] = abs(np.arange(510, 560)[:, None] - edge) <= 4
    return band


def protected_strip(x, y):
    return (ease((x - 226.7) / 1.6) * ease((405 - x) / 4)
            * ease((y - 518) / 3) * ease((553 - y) / 3))


def skirt_density(cel):
    alpha = cel[..., 3]
    red = cel[..., 0] / np.maximum(alpha, .0001)
    cloth = ease((.68 - red) / .2) * ease(alpha / .13)
    # Let mixed samples on the cloth-to-skin boundary contribute to the
    # fit, while leaving the leg beyond the immediate edge intact.
    adjacent = cv2.dilate(cloth, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return np.maximum(cloth, .48 * adjacent * ease(alpha / .16))


def fit(key, rendered):
    with Image.open(DEV / "nagi-fullbody-new-art-v3/art/shift-01.png") as source:
        resized = source.convert("RGBA").resize((600, 960), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (640, 960))
    canvas.paste(resized, (LEFT, 0))
    reference = np.asarray(canvas, dtype=np.float32)
    alpha_ref = reference[..., 3:4] / 255
    target = reference[..., :3] * alpha_ref + BACKGROUND * 255 * (1 - alpha_ref)

    x0, y0, x1, y1 = REGION
    area = np.s_[y0:y1, x0:x1]
    error = (rendered[area] * 255 - target[area]).reshape(-1, 3)
    left_band = hem_band(OUT_X, OUT_Y)
    full_band = full_hem_band(target)
    full_soft = cv2.GaussianBlur(full_band.astype(np.float32), (0, 0), 1.1)
    screen_gate = protected_strip(OUT_X, OUT_Y)
    weight = np.maximum(left_band, full_soft * screen_gate)[area]
    pale = (np.max(abs(target[area] - BACKGROUND * 255), axis=2) < 36) & (OUT_X[area] < 245)
    primary = full_band[area].ravel().astype(np.float32)
    left_score = left_band[area].ravel()
    fringe = (left_band[area] * pale).ravel()
    x, y = FORWARD_X[area], FORWARD_Y[area]
    left, top = np.floor(x).astype("int32"), np.floor(y).astype("int32")
    u, v = x - left, y - top
    neighbors = (
        (top, left, (1-u)*(1-v)), (top, left+1, u*(1-v)),
        (top+1, left, (1-u)*v), (top+1, left+1, u*v),
    )
    coverage = np.zeros(weight.size, dtype=np.float32)
    influence = {}
    ref_band = cv2.remap(full_soft, BACK_X, BACK_Y, cv2.INTER_LINEAR)
    source_band = np.maximum(hem_band(BACK_X, BACK_Y),
                             ref_band * protected_strip(BACK_X, BACK_Y)) * skirt_density(key)
    for rows, cols, amounts in neighbors:
        coverage += (key[rows, cols, 3] * amounts).ravel()
        for dest, (row, col, amount) in enumerate(zip(rows.ravel(), cols.ravel(), amounts.ravel(),
                                                     strict=True)):
            point = (row, col)
            if amount and source_band[point] > .10 and key[row, col, 3] > 0:
                influence.setdefault(point, []).append((dest, amount))
    solid = coverage >= .5
    entries = [(point, np.array([i for i, _ in samples]),
                np.array([f for _, f in samples], dtype=np.float32))
               for point, samples in influence.items()]
    orig_alpha = np.rint(key[..., 3] * 255).astype(np.int16)
    alpha = orig_alpha.copy()
    orig_color = np.rint(key[..., :3] / np.maximum(key[..., 3:4], .0001) * 255).astype(np.int16)
    color = orig_color.copy()
    bg = BACKGROUND * 255

    def error_cost(values, indices):
        loss = abs(values).sum(axis=1)
        return np.array((np.dot(primary[indices], loss), np.dot(left_score[indices], loss),
                         np.dot(fringe[indices], loss)))

    for size in (8, 5, 3, 2, 1, 1, 1, 1):
        for point, indices, fractions in entries:
            if not weight.ravel()[indices].any():
                continue
            a = int(alpha[point])
            rgb = color[point].copy()
            basis = (rgb - bg) * a / 255
            score = error_cost(error[indices], indices)
            best_score, best = 0., None
            for channel in range(4):
                for direction in (-1, 1):
                    ca, crgb = a, rgb.copy()
                    if channel == 3:
                        if orig_alpha[point] >= 230 or BACK_X[point] >= 245:
                            continue
                        ca += direction * size
                        if not max(0, orig_alpha[point] - 38) <= ca <= min(255, orig_alpha[point] + 16):
                            continue
                        if np.any((coverage[indices] + fractions * (ca - a) / 255 >= .5) != solid[indices]):
                            continue
                    else:
                        crgb[channel] += direction * size
                        if not 0 <= crgb[channel] <= 255 or abs(crgb[channel] - orig_color[point][channel]) > 24:
                            continue
                    change = fractions[:, None] * ((crgb - bg) * ca / 255 - basis)
                    cost = error_cost(error[indices] + change, indices) - score
                    # Both measures must be neutral or improve for each accepted step.
                    quality = float(cost[0] + cost[1] + 1.6 * cost[2])
                    if np.all(cost <= 1e-5) and quality < best_score - .01:
                        best_score, best = quality, (ca, crgb, change)
            if best is not None:
                ca, crgb, change = best
                alpha[point], color[point] = ca, crgb
                error[indices] += change
                coverage[indices] += fractions * (ca - a) / 255

    fitted = np.empty_like(key)
    fitted[..., 3] = alpha / 255
    fitted[..., :3] = color / 255 * fitted[..., 3:4]
    return fitted - key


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
            safety = protected_strip(BACK_X, BACK_Y) * skirt_density(cel)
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
        sample_region = np.s_[515:555, 226:407]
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v76", "tracking-v77")
                    .replace("追従 v76", "追従 v77"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.baseline, args.work)
