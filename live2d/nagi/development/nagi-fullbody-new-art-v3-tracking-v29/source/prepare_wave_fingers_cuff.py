"""Adjust the five fingertips and cuff around the illustrated wave-04 pose."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V28_SOURCE = ROOT.with_name(ROOT.name.removesuffix("29") + "28") / "source"
sys.path.insert(0, str(V28_SOURCE))
from prepare_wave_upper_sleeve import SIZE, SCALE, SX, SY, X, Y, ease, inputs, read_sprite, rows_in

WEIGHTS = {44: .11, 45: .39, 46: .76, 47: 1., 48: .76, 49: .42, 50: .15}
# Measured in the fixed 640×960 comparison frame at 1.70 seconds.
# The base of the palm and the wrist guide are fixed.
GUIDE = np.array([
    # Tips, from little finger to thumb.
    (170, 272, 2, -7), (170, 253, 6, -7), (176, 241, 9, -7),
    (190, 233, 12, -5), (222, 244, 9, 6),
    # Webs, palm, and wrist guides.
    (189, 275, 2, -3), (192, 265, 4, -4), (199, 258, 6, -3),
    (215, 261, 4, 2), (204, 270, -1, 1), (198, 281, -1, 1),
    (216, 280, -2, 2), (226, 281, 0, 0), (217, 291, 0, 0),
    (219, 301, 0, 0), (233, 294, 0, 0), (205, 307, 0, 0),
    # Exterior guides to confine the hand deformation.
    (155, 250, 0, 0), (163, 214, 0, 0), (217, 216, 0, 0),
    (246, 234, 0, 0), (247, 277, 0, 0), (173, 289, 0, 0),
], dtype="float32")


def hand_coordinates(cel):
    r, g, b, alpha = cel.transpose(2, 0, 1)
    selected = ((r > .56) & (r - g > .055) & (r - b > .078) & (alpha > .7)
                & (SX > 60) & (SX < 247) & (SY > 155) & (SY < 370))
    y, x = np.where(selected)
    center = np.array([np.median(x) * SCALE + 20, np.median(y) * SCALE])
    near_wrist = y >= y.max() - 5
    anchor = np.array([np.median(x[near_wrist]) * SCALE + 20, y.max() * SCALE])
    direction = center - anchor
    direction /= np.linalg.norm(direction)
    return center, direction


def kernel(squared):
    return squared * np.log(np.maximum(squared, 1e-8))


def finger_offsets(local_x, local_y, strength):
    initial = (GUIDE[:, :2] - (205, 271)) / 40
    moved = initial + GUIDE[:, 2:] * strength / 40
    delta = initial - moved
    basis = np.column_stack((np.ones(len(moved)), moved))
    radial = kernel(np.sum((moved[:, None] - moved[None, :]) ** 2, axis=2))
    system = np.block([[radial, basis], [basis.T, np.zeros((3, 3))]])
    fit = np.linalg.solve(system, np.vstack((delta, np.zeros((3, 2)))))
    dx = fit[-3, 0] + fit[-2, 0] * local_x + fit[-1, 0] * local_y
    dy = fit[-3, 1] + fit[-2, 1] * local_x + fit[-1, 1] * local_y
    for (x, y), (weight_x, weight_y) in zip(moved, fit[:-3], strict=True):
        influence = kernel((local_x - x) ** 2 + (local_y - y) ** 2)
        dx += influence * weight_x
        dy += influence * weight_y
    return dx * 40, dy * 40


def reshape(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cos = np.dot(ref_direction, direction)
    sin = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    offset_x, offset_y = SX - center[0], SY - center[1]
    ref_x = offset_x * cos + offset_y * sin + ref_center[0]
    ref_y = -offset_x * sin + offset_y * cos + ref_center[1]

    bounds = ((ref_x > 146) & (ref_x < 248) & (ref_y > 211) & (ref_y < 339)
              & (SX < 247))
    # The upper sleeve lies beyond this mask. At the wrist the cuff deformation
    # starts below the skin and fades to zero in the forearm.
    local_x, local_y = ref_x[bounds], ref_y[bounds]
    dx, dy = finger_offsets((local_x - 205) / 40, (local_y - 271) / 40, strength)
    guard = (ease((local_x - 146) / 18) * ease((248 - local_x) / 10)
             * ease((local_y - 211) / 15) * ease((292 - local_y) / 10))
    dx *= guard
    dy *= guard
    cuff = (ease((local_y - 302) / 12) * ease((339 - local_y) / 16)
            * ease((local_x - 193) / 12) * ease((242 - local_x) / 10))
    dx += strength * cuff * (1.6 - 2 * ease((local_x - 213) / 23))
    dy += strength * cuff * (2.6 - 8.6 * ease((local_x - 205) / 28))
    ref_overlap = ease((247 - SX[bounds]) / 8)
    dx *= ref_overlap
    dy *= ref_overlap
    sample_x, sample_y = X.copy(), Y.copy()
    sample_x[bounds] += (dx * cos - dy * sin) / SCALE
    sample_y[bounds] += (dx * sin + dy * cos) / SCALE

    premul = cel.copy()
    premul[..., :3] *= cel[..., 3:]
    out = cv2.remap(premul, sample_x, sample_y, cv2.INTER_LINEAR)
    np.divide(out[..., :3], out[..., 3:], out=out[..., :3], where=out[..., 3:] > 0)
    return np.where(((sample_x != X) | (sample_y != Y))[..., None], out, cel)


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v28", "tracking-v29")
                    .replace("追従 v28", "追従 v29"), encoding="utf8")
    rows = rows_in(base)
    peak = next(row for row in rows if row[0] == "WaveJoined19_047")
    reference = hand_coordinates(read_sprite(base, peak))
    changed = set()
    for row in rows:
        name = row[0]
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(row[4])
        if pose not in WEIGHTS:
            continue
        cel = read_sprite(base, row)
        adjusted = reshape(cel, reference, WEIGHTS[pose])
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
