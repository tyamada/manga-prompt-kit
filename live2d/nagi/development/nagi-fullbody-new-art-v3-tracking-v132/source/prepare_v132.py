"""Align the greeting's upper sleeve across the returning-arm exposures."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v131/source"))
from prepare_v131 import ARTS, SCALE, copy_inputs, rgb, skin, write_json

AUDIT = DEV / "nagi-fullbody-new-art-v3-tracking-v131/upper-arm-audit/edge-metrics.csv"
YS = np.array([245, 250, 255, 260, 265])
# Fade toward the previous and next exposures. The middle seven are corrected
# against the fixed-canvas outline measured in the original drawings.
FADE = {
    63: (0.5, 1.0, 1.0, 0.5, 0.5),
    64: (2.0, 3.5, 3.5, 4.0, 2.5),
    65: (2.0, 3.0, 4.0, 5.0, 4.0),
    73: (0.0, 0.0, -0.5, -1.0, -1.0),
}


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def edge_at(canvas):
    rgb16 = canvas[YS, 226:258].astype(np.int16)
    red, green, blue = rgb16.transpose(2, 0, 1)
    cloth = (blue - green >= 7) & (blue - red >= 4) & (red >= 110)
    return np.array([
        226 + next(i for i in range(len(row) - 3) if row[i:i + 4].all())
        for row in cloth
    ])


def correct_sleeve(rgba, sprite_xy, edge, correction):
    x, y = sprite_xy
    # The joined sprite uses the 640x960 comparison coordinate scale. The
    # measured color edge in the source appears about four pixels right of
    # the Core render. This margin keeps the source edge within the warp.
    iy, ix = np.mgrid[:rgba.shape[0], :rgba.shape[1]].astype(np.float32)
    gx = (ix + x) * SCALE + 20
    gy = (iy + y) * SCALE
    anchor_y = [236, *YS, 274, 286]
    span = np.interp(gy[:, 0], anchor_y,
                     [0, *correction, correction[-1] * .62, 0])[:, None]
    local_center = np.interp(gy[:, 0], YS, edge)[:, None] + 4
    destination_edge = local_center - span
    left, right = 221.0, 270.0
    width_left = np.maximum(destination_edge - left, 1)
    width_right = np.maximum(right - destination_edge, 1)
    falloff = np.where(gx < destination_edge,
                       smooth((gx - left) / width_left),
                       smooth((right - gx) / width_right))
    dx = span * falloff
    has_skin = skin(rgba[..., :3]) & (rgba[..., 3] > 48)
    distance = cv2.distanceTransform(np.uint8(~has_skin), cv2.DIST_L2, 5)
    sampled_distance = cv2.remap(distance, np.float32(ix + dx / SCALE), iy, cv2.INTER_LINEAR)
    dx *= smooth((np.minimum(distance, sampled_distance) - 3.2) / 4)
    # Remap the premultiplied pixels so transparent edge texels contribute
    # no color. Copy unmodified pixels exactly, including transparent RGB.
    field = rgba.astype(np.float32) / 255
    field[..., :3] *= field[..., 3:]
    remapped = cv2.remap(field, np.float32(ix + dx / SCALE), iy, cv2.INTER_LINEAR)
    opacity = remapped[..., 3:]
    changed = np.abs(dx) >= 1 / 64
    remapped[..., :3] /= np.maximum(opacity, 1e-8)
    out = rgba.copy()
    out[changed] = np.rint(np.clip(remapped[changed], 0, 1) * 255).astype(np.uint8)
    assert np.array_equal(rgba[has_skin], out[has_skin])
    return out


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    old_frames = np.memmap(base / "compare/continuity-v131.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
    schedule = np.loadtxt(base / "compare/continuity-v131.csv", delimiter=",")
    with AUDIT.open(encoding="utf-8") as stream:
        audit = {int(row["frame"]): row for row in csv.DictReader(stream)}
    plates = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((base / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    edits = []
    for frame in range(63, 74):
        selector = int(round(schedule[frame, 0]))
        name, x, y = plates[selector]
        audit_row = audit.get(frame)
        if audit_row:
            original = np.array([float(audit_row[f"reference_x_y{height}"]) for height in YS])
            edge = np.array([float(audit_row[f"render_x_y{height}"]) for height in YS])
            # Preserve the shoulder tip and narrow abrupt y-to-y changes.
            # A slight residual is preferable to moving the adjacent hand.
            correction = (edge - original) * .92
        else:
            edge = edge_at(old_frames[frame])
            correction = np.array(FADE[frame])
        path = work / f"{name}.png"
        with Image.open(path) as image:
            source = np.array(image.convert("RGBA"))
        updated = correct_sleeve(source, (x, y), edge, correction)
        Image.fromarray(updated).save(path, optimize=True)
        edits.append({"frame": frame, "motion_s": round((frame - 15) / 30, 3),
                      "selector": selector, "sprite": name,
                      "estimated_left_shift_px": np.round(correction, 3).tolist(),
                      "changed_texels": int(np.count_nonzero(np.any(source != updated, axis=2)))})
    java = work / "TrackingModel.java"
    text = java.read_text(encoding="utf-8").replace("tracking-v131", "tracking-v132").replace("追従 v131", "追従 v132")
    java.write_text(text, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"scan_rows": YS.tolist(), "edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
