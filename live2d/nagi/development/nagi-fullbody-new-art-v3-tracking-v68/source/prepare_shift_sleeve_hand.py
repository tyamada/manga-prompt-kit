"""Fit the left sleeve and hand to the registered shift-01 illustration."""
import argparse
import csv
from pathlib import Path
import sys
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v67/source"))
from prepare_shift_gaps import BACKGROUND, X, Y, ease, grey, inputs, read_sprite

SCALE = .9375
LEFT = 20
ANCHOR = 197
RADIUS = 6
OUT_Y, OUT_X = np.indices((960, 640), dtype=np.float32)
FORWARD_X = (OUT_X + .5 - LEFT) / SCALE - .5
FORWARD_Y = (OUT_Y + .5) / SCALE - .5
BACK_X = (X + .5) * SCALE + LEFT - .5
BACK_Y = (Y + .5) * SCALE - .5


def gate(x, y):
    skirt_boundary = np.interp(y[:, 0],
        (392, 420, 455, 474, 495, 513, 521, 527, 534, 563),
        (269, 258, 244, 240, 236, 230, 226, 224, 222.5, 222))[:, None]
    return (ease((x - 180) / 10) * ease((skirt_boundary - x) / 3.5)
            * ease((y - 393) / 23) * ease((568 - y) / 12)).astype(np.float32)


def forward(cel):
    return cv2.remap(cel, FORWARD_X, FORWARD_Y, cv2.INTER_LINEAR)


def fit(key, rendered):
    with Image.open(DEV / "nagi-fullbody-new-art-v3/art/shift-01.png") as raw:
        resized = raw.convert("RGBA").resize((600, 960), Image.Resampling.LANCZOS)
    target = Image.new("RGBA", (640, 960), (0, 0, 0, 0))
    target.paste(resized, (LEFT, 0))
    reference = np.asarray(target, dtype=np.float32) / 255
    alpha_ref = reference[..., 3:4]
    reference_rgb = reference[..., :3] * alpha_ref + BACKGROUND * (1 - alpha_ref)
    weight = gate(OUT_X, OUT_Y)[..., None]
    source_weight = gate(BACK_X, BACK_Y)[..., None]
    initial = forward(key)
    fitted = key.copy()
    for _ in range(16):
        drawn = forward(fitted)
        delta = drawn - initial
        rgb_error = (reference_rgb - (rendered + delta[..., :3]
                                      - BACKGROUND * delta[..., 3:4])) * weight
        alpha_error = (alpha_ref - drawn[..., 3:4]) * weight
        residual = np.concatenate((rgb_error + BACKGROUND * alpha_error, alpha_error), axis=2)
        step = cv2.remap(residual, BACK_X, BACK_Y, cv2.INTER_LINEAR)
        fitted += .7 * step * source_weight
        np.clip(fitted[..., 3:4], 0, 1, out=fitted[..., 3:4])
        np.clip(fitted[..., :3], 0, fitted[..., 3:4], out=fitted[..., :3])
    return fitted - key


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
    key, _ = read_sprite(base, rows[ANCHOR])
    delta = fit(key, rendered[30].astype(np.float32) / 255)
    key_gray = grey(key)
    keep_skirt = (BACK_Y < 522) | (BACK_X < 223)
    for pose in range(ANCHOR - RADIUS + 1, ANCHOR + RADIUS):
        name, x, y = rows[pose]
        cel, (h, w) = read_sprite(base, rows[pose])
        if pose == ANCHOR:
            moved = delta
        else:
            flow = cv2.calcOpticalFlowFarneback(grey(cel), key_gray, None, .5, 3, 21, 3, 5, 1.2, 0)
            moved = cv2.remap(delta, X + flow[..., 0], Y + flow[..., 1], cv2.INTER_LINEAR)
            moved *= keep_skirt[..., None]
        strength = float(ease(1 - abs(pose - ANCHOR) / RADIUS))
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v67", "tracking-v68")
                    .replace("追従 v67", "追従 v68"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("baseline_render", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.baseline_render, args.work)
