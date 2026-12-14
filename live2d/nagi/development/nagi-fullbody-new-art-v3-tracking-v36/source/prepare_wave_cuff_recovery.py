"""Recover the cuff seam edges at the fixed Core comparison resolution."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V35_SOURCE = ROOT.with_name(ROOT.name.removesuffix("36") + "35") / "source"
sys.path.insert(0, str(V35_SOURCE))
from prepare_wave_cuff_edge import (SCALE, SX, SY, WEIGHTS, ease, hand_coordinates,
                                     inputs, read_sprite, remap, rows_in, seam_ridge)


def projection_columns(x, y, width):
    # The Core preview uses 600 pixels across the 640-pixel source and samples
    # the four texture texels around each projected pixel center.
    u = (x + .5 - 20) / SCALE - .5
    v = (y + .5) / SCALE - .5
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    right, bottom = u - i, v - j
    base = j * width + i
    return u, v, np.stack((base, base + 1, base + width, base + width + 1), axis=-1), np.stack(
        ((1 - right) * (1 - bottom), right * (1 - bottom),
         (1 - right) * bottom, right * bottom), axis=-1)


def cuff_patch(cel, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cosine = np.dot(ref_direction, direction)
    sine = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    columns, ridge = seam_ridge(cel, center, ref_center, cosine, sine)
    corners = np.array([[207, 308], [239, 308], [207, 331], [239, 331]]) - ref_center
    rotation = np.array([[cosine, -sine], [sine, cosine]])
    projected = corners @ rotation.T + center
    x0, y0 = np.floor(projected.min(axis=0)).astype(int)
    x1, y1 = np.ceil(projected.max(axis=0)).astype(int)
    x, y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    u, v, ids, weights = projection_columns(x, y, cel.shape[1])
    local = (np.stack((x, y), axis=-1) - center) @ rotation + ref_center
    ref_x, ref_y = local[..., 0], local[..., 1]
    distance = ref_y - np.interp(ref_x, columns, ridge)

    flat = cel.reshape(-1, 4)
    current = (flat[ids] * weights[..., None]).sum(axis=-2)
    edge = np.abs(distance)
    extent = 1.22 * (ease((edge - .62) / .62) * ease((2.9 - edge) / .9))
    farther = remap(cel, u - extent * np.sign(distance) * sine / SCALE,
                    v + extent * np.sign(distance) * cosine / SCALE)
    weight = (strength * ease((ref_x - 211) / 3) * ease((236 - ref_x) / 3)
              * ease((np.minimum(current[..., 3], farther[..., 3]) - .93) / .05))
    lift = np.clip(np.mean(farther[..., :3] - current[..., :3], axis=2), 0, .112)
    # Maintain the ridge luminance and local contrast after edge recovery.
    hold = .0122 * np.exp(-.5 * (distance / .68) ** 2)
    target = (weight * (lift - hold)).ravel()

    # Solve for small changes to the source texels so bilinear filtering gives
    # the requested screen-space change and preserves the dark line center.
    # The zero targets outside the band prevent a halo on the cloth.
    unique, indices = np.unique(ids.ravel(), return_inverse=True)
    indices = indices.reshape(-1, 4)
    weights = weights.reshape(-1, 4)
    source_y, source_x = np.unravel_index(unique, cel.shape[:2])
    local_x = (SX[source_y, source_x] - center[0]) * cosine + (
        SY[source_y, source_x] - center[1]) * sine + ref_center[0]
    local_y = -(SX[source_y, source_x] - center[0]) * sine + (
        SY[source_y, source_x] - center[1]) * cosine + ref_center[1]
    color = flat[unique]
    red, green, blue, alpha = color.T
    skin = ((red > .49) & (red - green > .04) & (red - blue > .062))
    editable = ((abs(local_y - np.interp(local_x, columns, ridge)) < 3.3)
                & (local_x > 210) & (local_x < 237) & (SX[source_y, source_x] < 243)
                & (alpha > .97) & ~skin)
    diff = np.zeros(len(unique), dtype="float64")
    for _ in range(34):
        error = target - (diff[indices] * weights).sum(axis=1)
        step = np.bincount(indices.ravel(), (weights * error[:, None]).ravel(), minlength=len(diff))
        diff = np.clip(diff + .72 * (step - .038 * diff), -.125, .180) * editable

    adjusted = cel.copy().reshape(-1, 4)
    adjusted[unique, :3] = np.clip(color[:, :3] + diff[:, None], 0, 1)
    return adjusted.reshape(cel.shape)


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v35", "tracking-v36")
                    .replace("追従 v35", "追従 v36"), encoding="utf8")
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
        adjusted = cuff_patch(cel, reference, WEIGHTS[pose])
        assert np.array_equal(cel[..., 3], adjusted[..., 3])
        assert np.array_equal(cel[SX >= 243], adjusted[SX >= 243])
        sprite = Image.fromarray(np.rint(adjusted * 255).astype("uint8"), "RGBA")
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
