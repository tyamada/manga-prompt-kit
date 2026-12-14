"""Restore the illustrated finger contours and smooth the upper cuff edge."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V29_SOURCE = ROOT.with_name(ROOT.name.removesuffix("30") + "29") / "source"
sys.path.insert(0, str(V29_SOURCE))
from prepare_wave_fingers_cuff import (SIZE, SCALE, SX, SY, X, Y, ease,
    hand_coordinates, inputs, read_sprite, rows_in)
from prepare_return_sleeve import ART

WEIGHTS = {44: .10, 45: .31, 46: .69, 47: 1., 48: .69, 49: .34, 50: .12}
CUFF_ROWS = (297, 299, 300, 301, 302, 303, 304, 306, 308, 311, 314, 318, 323)
CUFF_SHIFT = (0, .05, .45, 1.0, 1.7, 2.7, 4.1, 4.9, 4.9, 3.1, 1.6, .65, 0)


def remap(image, map_x, map_y):
    premul = image.copy()
    premul[..., :3] *= image[..., 3:]
    out = cv2.remap(premul, map_x.astype("float32"), map_y.astype("float32"), cv2.INTER_LINEAR)
    np.divide(out[..., :3], out[..., 3:], out=out[..., :3], where=out[..., 3:] > 0)
    return out


def signed_distance(alpha):
    flags = (alpha >= .47).astype("uint8")
    return (cv2.distanceTransform(flags, cv2.DIST_L2, 5)
            - cv2.distanceTransform(1 - flags, cv2.DIST_L2, 5))


def match_depth(image, distance, target):
    # Compare the ink at matching distances from the shape edge. Sampling ink
    # at fixed pixel locations would show both source outlines in mid-transition.
    gy, gx = np.gradient(cv2.GaussianBlur(distance, (3, 3), .55))
    length = np.maximum(np.hypot(gx, gy), .5)
    delta = np.clip(target - distance, -12, 12) / length
    return remap(image, X + gx * delta, Y + gy * delta)


def draw_fingers(current, art, ref_x, ref_y, strength):
    # The stable palm, wrist, and sleeve stay on the assembled cel.
    # The matte ends in the gap between the thumb and the upper sleeve.
    donor_limit = np.interp(ref_y, (211, 252, 273, 286), (240, 239, 233, 226))
    target_x = ref_x + .85
    target_y = ref_y
    illustration = remap(art, (target_x - 20) / SCALE, target_y / SCALE)
    donor_guard = ease((donor_limit - target_x) / 2.6)
    illustration[..., 3] *= donor_guard
    active = strength ** 1.15 * ease((283 - ref_y) / 15) * ease((ref_y - 207) / 12)
    active *= ease((247 - SX) / 9) * ease((donor_limit + 2 - ref_x) / 8)
    if strength == 1:
        # Take the whole reference outline at the tips at the comparison pose.
        active = np.where((ref_y >= 221) & (ref_y <= 264) & (SX < 237)
                          & (ref_x < donor_limit - 2), 1, active)
    a, b = current[..., 3], illustration[..., 3]
    source_distance, art_distance = signed_distance(a), signed_distance(b)
    distance = source_distance * (1 - active) + art_distance * active
    first = match_depth(current, source_distance, distance)
    second = match_depth(illustration, art_distance, distance)
    result = np.empty_like(current)
    coverage = np.clip(.5 + .5 * distance, 0, 1)
    result[..., 3] = coverage * np.maximum(a, b)
    old_weight, new_weight = (1 - active) * first[..., 3], active * second[..., 3]
    total = old_weight + new_weight
    colors = old_weight[..., None] * first[..., :3] + new_weight[..., None] * second[..., :3]
    result[..., :3] = current[..., :3]
    np.divide(colors, total[..., None], out=result[..., :3], where=total[..., None] > 0)
    result = np.where((active >= .995)[..., None], illustration, result)
    return np.where((active > .015)[..., None], result, current)


def smooth_cuff(current, ref_x, ref_y, cos, sin, strength):
    profile = np.interp(ref_y, CUFF_ROWS, CUFF_SHIFT, left=0, right=0)
    band = ease((ref_x - 193) / 10) * ease((221 - ref_x) / 10)
    shift = profile * band * strength
    sample_x, sample_y = X + shift * cos / SCALE, Y + shift * sin / SCALE
    red, green, blue, alpha = current.transpose(2, 0, 1)
    skin = ((red > .49) & (red-green > .045) & (red-blue > .065) & (alpha > .18))
    protected = cv2.dilate(skin.astype("uint8"), np.ones((3, 3), dtype="uint8"))
    pulled_skin = cv2.remap(protected, sample_x.astype("float32"), sample_y.astype("float32"),
                           cv2.INTER_NEAREST)
    enable = (shift > .01) & ((protected | pulled_skin) == 0) & (SX < 238)
    smoothed = remap(current, sample_x, sample_y)
    return np.where(enable[..., None], smoothed, current)


def reshape(cel, art, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cos = np.dot(ref_direction, direction)
    sin = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    offset_x, offset_y = SX - center[0], SY - center[1]
    ref_x = offset_x * cos + offset_y * sin + ref_center[0]
    ref_y = -offset_x * sin + offset_y * cos + ref_center[1]
    fingers = draw_fingers(cel, art, ref_x, ref_y, strength)
    return smooth_cuff(fingers, ref_x, ref_y, cos, sin, strength)


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v29", "tracking-v30")
                    .replace("追従 v29", "追従 v30"), encoding="utf8")
    rows = rows_in(base)
    peak = next(row for row in rows if row[0] == "WaveJoined19_047")
    reference = hand_coordinates(read_sprite(base, peak))
    with Image.open(ART) as drawing:
        art = np.asarray(drawing.crop((0, 0, *SIZE)).convert("RGBA"), dtype="float32") / 255
    changed = set()
    for row in rows:
        name = row[0]
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(row[4])
        if pose not in WEIGHTS:
            continue
        cel = read_sprite(base, row)
        adjusted = reshape(cel, art, reference, WEIGHTS[pose])
        assert np.array_equal(cel[SX >= 247], adjusted[SX >= 247])
        sprite = Image.fromarray(np.rint(np.clip(adjusted, 0, 1) * 255).astype("uint8"), "RGBA")
        box = sprite.getbbox()
        sprite.crop(box).save(work / f"{name}.png", optimize=True)
        row[1:3] = map(str, box[:2])
        changed.add(pose)
    if changed != WEIGHTS.keys():
        raise ValueError(f"Missing exposures: {WEIGHTS.keys() - changed}")
    with (work / "sprites.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    main(args.base, args.work)
