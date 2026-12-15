"""Smooth the shoulder-to-wrist greeting exposures around the elbow and wrist."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
BASE = DEV / "nagi-fullbody-new-art-v3-tracking-v132"
sys.path.insert(0, str(BASE / "source"))
from prepare_v132 import ARTS, SCALE, copy_inputs, rgb, smooth, write_json

JOINTS = BASE / "joint-audit/joint-metrics.csv"
# x/y shift at the visible hand–cuff boundary, followed by the vertical
# shift at the elbow sleeve tip. Adjacent exposures ease into the edit.
POSES = {
    64: ((0, 1), 0),
    65: ((1.5, 5.5), .8),
    66: ((3, 9), 0),
    67: ((1.8, 6.7), 3.7),
    68: ((.5, 7.5), 6.5),
    69: ((0, 10.8), 7.4),
    70: ((0, 9.8), 8),
    71: ((0, 8.3), 4.8),
    72: ((0, .2), 1),
}
# Pale openings measured in the registered render. The next three frames
# need the same backing to keep the bright shape from reappearing.
HAIR_GAPS = {
    71: (235.6, 334.7, 4, 10),
    72: (232.0, 334.0, 4, 11),
    73: (229.0, 334.2, 4, 13),
    74: (227.3, 335.0, 4, 16),
    75: (226.7, 336.4, 3, 14),
}


def add_hair_backing(rgba, gx, gy, gap):
    cx, cy, width, height = gap
    dr = np.hypot((gx - cx) / (width * .75 + 2), (gy - cy) / (height * .63 + 2))
    fill = .98 * (1 - smooth((dr - .43) / .57))
    old_alpha = rgba[..., 3]
    dark = (old_alpha > .8) & (dr < 2.1) & (rgba[..., 0] < .43) & (rgba[..., 2] > rgba[..., 0])
    color = np.median(rgba[dark, :3], axis=0)
    # Insert backing below the existing sleeve and hair pixels. Their RGB
    # and alpha contribution stay intact where the layer is already opaque.
    coverage = fill * (1 - old_alpha)
    rgba[..., :3] += coverage[..., None] * color
    rgba[..., 3] += coverage
    return rgba


def hand_weight(rgba, gx, gy, wrist):
    r, g, b = rgba[..., :3].transpose(2, 0, 1)
    xx, yy = wrist
    skin = ((r - g > 13) & (r - b > 17) & (r > 135) & (rgba[..., 3] > 100)
            & (gx < xx + 20) & (gy < yy + 9) & (gy > yy - 116))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(np.uint8(skin))
    hand = labels == 1 + stats[1:, -1].argmax()
    dist = cv2.distanceTransform(np.uint8(~hand), cv2.DIST_L2, 5) * SCALE
    core = 1 - smooth((dist - 4) / 24)
    arm_gate = 1 - smooth((gx - 220) / 16)
    low_gate = smooth((gy - 281) / 18)
    across_shoulder = np.maximum(arm_gate, low_gate)
    protected_hand = 1 - smooth((dist - 3) / 5)
    return np.maximum(core * across_shoulder, protected_hand)


def adjust(source, placement, wrist, elbow, displacement, gap):
    x, y = placement
    iy, ix = np.mgrid[:source.shape[0], :source.shape[1]].astype(np.float32)
    gx = (ix + x) * SCALE + 20
    gy = (iy + y) * SCALE
    rgba = source.astype(np.float32) / 255
    rgba[..., :3] *= rgba[..., 3:]
    if gap:
        add_hair_backing(rgba, gx, gy, gap)
    if displacement:
        dx_wrist, dy_wrist = displacement[0]
        dy_elbow = displacement[1]
        shoulder_mask = smooth((gy - 287) / 18)
        elbow_gate = (1 - smooth((np.abs(gx - elbow[0]) - 10) / 22)) * shoulder_mask
        elbow_gate *= 1 - smooth((np.abs(gy - (elbow[1] - 5)) - 12) / 29)
        weight = hand_weight(source, gx, gy, wrist)
        dx = np.float32(dx_wrist * weight / SCALE)
        dy = np.float32((dy_wrist * weight + dy_elbow * elbow_gate * (1 - weight)) / SCALE)
        # Invert the smooth displacement. This samples the hand and cuff as
        # one surface rather than stretching the hand away from the cuff.
        mx, my = ix.copy(), iy.copy()
        for _ in range(12):
            mx, my = (ix - cv2.remap(dx, mx, my, cv2.INTER_LINEAR),
                      iy - cv2.remap(dy, mx, my, cv2.INTER_LINEAR))
        rgba = cv2.remap(rgba, mx, my, cv2.INTER_LINEAR)
    opacity = rgba[..., 3:]
    rgb01 = rgba[..., :3] / np.maximum(opacity, 1e-8)
    out = np.rint(np.clip(np.concatenate((rgb01, opacity), axis=2), 0, 1) * 255).astype(np.uint8)
    # Keep the original RGB payload in fully transparent pixels.
    out[..., :3][out[..., 3] == 0] = source[..., :3][out[..., 3] == 0]
    return out


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v132.csv", delimiter=",")
    plates = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((base / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    with JOINTS.open(encoding="utf-8") as stream:
        records = {int(row["frame"]): row for row in csv.DictReader(stream) if row["source"] == "v132"}
    anchors = {64: ((213.4, 281.3), (239, 365)), 65: ((216.6, 290.1), (239.5, 366))}
    edits = []
    for frame in sorted(POSES.keys() | HAIR_GAPS.keys()):
        idx = int(round(schedule[frame, 0]))
        name, x, y = plates[idx]
        row = records.get(frame)
        wrist, elbow = None, None
        if row:
            wrist = tuple(float(row[f"wrist_skin_{axis}"]) for axis in ("x", "y"))
            elbow = tuple(float(row[f"elbow_sleeve_{axis}"]) for axis in ("x", "y"))
        elif frame in anchors:
            wrist, elbow = anchors[frame]
        path = work / f"{name}.png"
        with Image.open(path) as image:
            original = np.array(image.convert("RGBA"))
        result = adjust(original, (x, y), wrist, elbow, POSES.get(frame), HAIR_GAPS.get(frame))
        Image.fromarray(result).save(path, optimize=True)
        edits.append({"frame": frame, "time_s": round((frame - 15) / 30, 3), "sprite": name,
                      "wrist_elbow_displacement_px": POSES.get(frame), "hair_gap": HAIR_GAPS.get(frame),
                      "changed_texels": int(np.count_nonzero(np.any(original != result, axis=2)))})
    java = work / "TrackingModel.java"
    text = java.read_text(encoding="utf-8").replace("tracking-v132", "tracking-v133").replace("追従 v132", "追従 v133")
    java.write_text(text, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
