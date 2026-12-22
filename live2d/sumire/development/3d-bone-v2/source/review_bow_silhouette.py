"""Compare the deep-bow silhouette at the established Core camera and floor line."""
import csv
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from review_bow_seam import frame, original
from review_bow_upper import FRAME_COUNT, FPS, OUT, PEAK, ROOT, count_difference, panel

BASE = "23b6de1d"
FRAMES = (132, 142, 148, 157, 169, 179, 189, 204)


def skirt_edges(im, x):
    # The skirt is the continuous dark navy band at these three columns.
    rgb = np.asarray(im, dtype=np.int16)[345:610, x-1:x+2]
    r, g, b = rgb.transpose(2, 0, 1)
    mask = ((r < 115) & (b > r + 9) & (b > g + 4)).sum(axis=1) >= 2
    ends = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    start, end = max(ends.reshape((-1, 2)), key=lambda bounds: bounds[1] - bounds[0])
    return int(start + 345), int(end + 344)


def projected_joints(src):
    return {row["joint"]: row for row in csv.DictReader(src) if int(row["frame"]) == PEAK}


def review(before, after):
    pose = (original(), frame(before, PEAK), frame(after, PEAK))
    with (OUT / "bow-silhouette-landmarks.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("x", "original_top_y", "before_top_y", "after_top_y",
                    "original_hem_y", "before_hem_y", "after_hem_y"))
        for x in (190, 256, 320):
            edges = [skirt_edges(i, x) for i in pose]
            w.writerow((x, *(y for column in zip(*edges) for y in column)))
    rel = "live2d/sumire/development/3d-bone-v2"
    old = subprocess.check_output(["git", "show", f"{BASE}:{rel}/verification/bone-projection-frames.csv"],
                                  cwd=ROOT, text=True)
    old_joints = projected_joints(io.StringIO(old))
    with (OUT / "bone-projection-frames.csv").open(encoding="utf-8") as f:
        new_joints = projected_joints(f)
    names = ("shoulderR", "elbowR", "wristR", "shoulderL", "elbowL", "wristL", "chest", "pelvis")
    with (OUT / "bow-silhouette-joints.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("bone", "before_x", "before_y", "before_z", "after_x", "after_y", "after_z"))
        for bone in names:
            w.writerow((bone, *(rows[bone][k] for rows in (old_joints, new_joints)
                                for k in ("screen_x", "screen_y", "z"))))
    idle = frame(after, 0)
    result = dict(
        baseline=BASE, frames=FRAME_COUNT, fps=FPS,
        max_changed_pixels_y720_through_floor=max(
            count_difference(frame(before, n), frame(after, n), 720) for n in range(FRAME_COUNT)),
        max_changed_pixels_before_bow=max(
            count_difference(frame(before, n), frame(after, n)) for n in range(117)),
        idle_after_shift_pixel_difference=count_difference(idle, frame(after, 115)),
        idle_after_bow_pixel_difference=count_difference(idle, frame(after, 204)),
    )
    with (OUT / "contacts-core.csv").open(encoding="utf-8") as f:
        contact = next(csv.DictReader(f))
    if (result["max_changed_pixels_y720_through_floor"] or result["idle_after_shift_pixel_difference"]
            or result["idle_after_bow_pixel_difference"] or result["max_changed_pixels_before_bow"] > 2):
        raise ValueError(result)
    result["shoe_vertex_samples"] = int(contact["samples"])
    result["max_shoe_vertex_error_px"] = float(contact["max_shoe_vertex_difference_px"])
    (OUT / "bow-silhouette-results.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    panel([[("BOW ART - shoe aligned", pose[0]), ("BEFORE 6.167 s", pose[1]),
            ("AFTER 6.167 s", pose[2])]], "bow-silhouette-full.jpg", scale=.75)
    panel([[(f"{title} {n/FPS:.3f} s", frame(folder, n)) for n in FRAMES[start:start+4]]
           for start in (0, 4)
           for title, folder in (("BEFORE", before), ("AFTER", after))],
          "bow-silhouette-frames.jpg", box=(65, 171, 448, 632), scale=.76)


if __name__ == "__main__":
    review(*map(Path, sys.argv[1:]))
