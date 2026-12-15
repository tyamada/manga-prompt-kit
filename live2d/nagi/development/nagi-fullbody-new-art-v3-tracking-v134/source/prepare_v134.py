"""Taper the dark boundary at the returning elbow to the registered drawing."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v133/source"))
from prepare_v133 import ARTS, SCALE, copy_inputs, rgb, smooth, write_json

ART = DEV / "nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f072.png"
# Trace the right edge of the dark area on the registered F072 drawing,
# then follow the same boundary on neighboring exposures as the arm lowers.
HEIGHTS = np.array([325, 329, 332, 336, 340, 344, 349])
CURVES = {
    71: (237, 235.5, 236, 236.5, 236, 235, 234),
    72: (234, 233, 230, 229, 230, 231, 232),
    73: (232, 232, 231, 230, 229, 227, 227),
    74: (229, 229.5, 229, 229, 228, 228, 226),
    75: (227, 228, 227, 227.5, 227, 226.5, 226),
    76: (227, 227, 227, 226, 226, 226, 227),
}


LEFT_TIPS = {
    71: (224, 226, 228, 229, 230.5, 235, 237),
    72: (217, 219, 222.5, 225.5, 228, 230.5, 234),
    73: (213, 214, 214.5, 215, 217.5, 224, 230),
}


def adjust(source, x, y, curve, left_tip):
    iy, ix = np.mgrid[:source.shape[0], :source.shape[1]].astype(np.float32)
    gx, gy = (ix + x) * SCALE + 20, (iy + y) * SCALE
    edge = np.interp(gy[:, 0], HEIGHTS, curve)[:, None]
    rgba = source.astype(np.float32)
    # Pick colors from the intact fabric and from the adjacent opaque hair.
    # Low-alpha interior pixels must not contribute their stored RGB.
    sleeve_x = np.float32((edge + 12 - 20) / SCALE - x)
    sampled = cv2.remap(rgba, sleeve_x, iy[:, :1], cv2.INTER_LINEAR)
    cloth = np.clip(sampled[..., :3], [196, 184, 204], [231, 224, 239])
    hair_mask = ((gy >= 324) & (gy <= 343) & (gx >= edge - 12)
                 & (gx <= edge + 3) & (rgba[..., 3] > 220) & (rgba[..., 0] < 116))
    hair = np.median(rgba[hair_mask, :3], axis=0)
    if not np.isfinite(hair).all():
        raise ValueError("No opaque hair next to the elbow boundary.")
    alpha = rgba[..., 3] / 255
    shown = rgba[..., 0] * alpha + 244 * (1 - alpha)
    fabric_side = smooth((gx - edge + 1) / 2.5)
    side_color = (1 - fabric_side[..., None]) * hair + fabric_side[..., None] * cloth
    if left_tip:
        left_edge = np.interp(gy[:, 0], HEIGHTS, left_tip)[:, None]
        fabric_side = np.maximum(fabric_side, 1 - smooth((gx - left_edge + .7) / 2))
        side_color = (1 - fabric_side[..., None]) * hair + fabric_side[..., None] * cloth
    core = smooth((gx - edge + 9) / 4) * (1 - smooth((gx - edge - 11) / 5))
    core *= smooth((gy - 326.5) / 4) * (1 - smooth((gy - 345) / 4))
    need_fabric = smooth((cloth[..., 0] - shown - 7) / 38)
    need_hair = np.maximum(smooth((shown - 119) / 60), 1 - alpha)
    needs_fill = smooth((.88 - alpha) / .55)
    weight = core * np.maximum(fabric_side * need_fabric + (1 - fabric_side) * need_hair, needs_fill)
    # Add the opaque color only inside the local overlap. The outer sleeve
    # and the silhouette are beyond the support of this patch.
    fill = weight * (1 - alpha)
    final_alpha = alpha + fill
    premul = rgba[..., :3] * alpha[..., None]
    color = premul + (side_color * alpha[..., None] - premul) * weight[..., None]
    color += side_color * fill[..., None]
    result = source.copy()
    affected = weight > 1 / 510
    result[..., :3][affected] = np.rint(np.clip(color[affected] / np.maximum(final_alpha[affected, None], 1e-6),
                                               0, 255)).astype(np.uint8)
    result[..., 3][affected] = np.rint(final_alpha[affected] * 255).astype(np.uint8)
    return result



def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v133.csv", delimiter=",")
    plates = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((base / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    edits = []
    for frame, curve in CURVES.items():
        name, x, y = plates[int(round(schedule[frame, 0]))]
        path = work / f"{name}.png"
        with Image.open(path) as im:
            source = np.array(im.convert("RGBA"))
        result = adjust(source, x, y, curve, LEFT_TIPS.get(frame))
        Image.fromarray(result).save(path, optimize=True)
        edits.append({"frame": frame, "time_s": round((frame-15)/30, 3), "sprite": name,
                      "changed_texels": int(np.count_nonzero(np.any(source != result, axis=-1))),
                      "curve_x_px": curve})
    java = work / "TrackingModel.java"
    text = java.read_text(encoding="utf-8").replace("tracking-v133", "tracking-v134").replace("追従 v133", "追従 v134")
    java.write_text(text, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"reference": ART.relative_to(DEV).as_posix(), "edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "work", "out"):
        parser.add_argument(key, type=Path)
    prepare(**vars(parser.parse_args()))
