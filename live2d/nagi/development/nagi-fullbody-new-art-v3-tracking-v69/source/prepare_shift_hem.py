"""Match the left skirt hem color while keeping its original alpha."""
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
    grey, inputs, read_sprite,
)

RADIUS = 5


def hem_band(x, y):
    outline = np.interp(x[0], (225, 229, 235, 243, 249, 252, 258, 267),
                       (527, 529, 532, 535, 537, 536, 537, 540))[None, :]
    return (ease((x - 226.7) / 3) * ease((267 - x) / 9)
            * ease((5 - abs(y - outline)) / 3)).astype(np.float32)


def skirt_density(cel):
    alpha = cel[..., 3]
    red = cel[..., 0] / np.maximum(alpha, .0001)
    return ease((.68 - red) / .2) * ease(alpha / .35)


def fit(key, rendered):
    with Image.open(DEV / "nagi-fullbody-new-art-v3/art/shift-01.png") as source:
        resized = source.convert("RGBA").resize((600, 960), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (640, 960), (0, 0, 0, 0))
    canvas.paste(resized, (LEFT, 0))
    reference = np.asarray(canvas, dtype=np.float32) / 255
    alpha = reference[..., 3:4]
    target = reference[..., :3] * alpha + BACKGROUND * (1 - alpha)
    weight = hem_band(OUT_X, OUT_Y)[..., None]
    source_weight = (hem_band(BACK_X, BACK_Y) * skirt_density(key))[..., None]
    rgb = key[..., :3].copy()
    initial = forward(rgb)
    for _ in range(12):
        estimated = rendered + forward(rgb) - initial
        residual = (target - estimated) * weight
        step = cv2.remap(residual, BACK_X, BACK_Y, cv2.INTER_LINEAR)
        rgb += .65 * step * source_weight
        np.clip(rgb, 0, key[..., 3:4], out=rgb)
    return rgb - key[..., :3]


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
        alpha = cel[patch][changed, 3:4]
        rgb = (cel[patch][changed, :3] + strength * moved[patch][changed]) / np.maximum(alpha, .0001)
        pixels[changed, :3] = np.rint(np.clip(rgb, 0, 1) * 255).astype("uint8")
        Image.fromarray(pixels).save(work / f"{name}.png", optimize=True)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v68", "tracking-v69")
                    .replace("追従 v68", "追従 v69"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.baseline, args.work)
