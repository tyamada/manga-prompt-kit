"""Check the shoulder revision against Core renders of commit 20150833."""
import csv
import json
import subprocess
import sys
from pathlib import Path

from review_bow_seam import frame, original
from review_bow_upper import FRAME_COUNT, FPS, OUT, ROOT, count_difference, panel

BASE = "20150833"


def unaffected_model_data():
    relative = "live2d/sumire/development/3d-bone-v2"
    files = ["runtime/full-body-acceptance.motion3.json"]
    files += [f"source/parts/{p.name}" for p in (ROOT / "source/parts").glob("Head*.png")]
    for file in files:
        old = subprocess.check_output(["git", "show", f"{BASE}:{relative}/{file}"], cwd=ROOT)
        if old != (ROOT / file).read_bytes():
            raise ValueError(f"Unexpected change in {file}")
    old_grid = subprocess.check_output(
        ["git", "show", f"{BASE}:{relative}/source/projection.csv"], cwd=ROOT, text=True)
    grid = (ROOT / "source/projection.csv").read_text(encoding="utf-8")
    def locked_rows(text):
        return [row for row in text.splitlines() if not row.startswith(("ArmL,", "ArmR,"))]
    if locked_rows(old_grid) != locked_rows(grid):
        raise ValueError("Projection data outside the arms changed")


def audit(before, after):
    unaffected_model_data()
    lower = max(count_difference(frame(before, n), frame(after, n), 500) for n in range(FRAME_COUNT))
    idle = frame(after, 0)
    shift_return = count_difference(idle, frame(after, 115))
    bow_return = count_difference(idle, frame(after, 204))
    with (OUT / "contacts-core.csv").open(encoding="utf-8") as f:
        feet = next(csv.DictReader(f))
    result = {
        "baseline": BASE, "frames": FRAME_COUNT, "fps": FPS,
        "max_changed_pixels_y500_through_floor": lower,
        "idle_after_shift_pixel_difference": shift_return,
        "idle_after_bow_pixel_difference": bow_return,
        "shoe_vertex_error_px": float(feet["max_shoe_vertex_difference_px"]),
        "shoe_vertex_samples": int(feet["samples"]),
        "head_art_and_non_arm_projection_identical": True,
        "motion_file_identical": True,
    }
    if any((lower, shift_return, bow_return)) or result["shoe_vertex_error_px"] >= 1e-4:
        raise ValueError(result)
    (OUT / "bow-shoulders-results.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")


def sheets(before, after):
    frames = (0, 132, 142, 148, 157, 171, 180, 204)
    panel([[(f"{title} {n/FPS:.3f} s", frame(folder, n)) for n in frames[start:start+4]]
           for start in (0, 4)
           for title, folder in (("BEFORE", before), ("AFTER", after))],
          "bow-shoulders-close-up.png", box=(100, 190, 412, 410))
    panel([[("BOW ART - shoe aligned", original()),
            ("BEFORE 6.167 s", frame(before, 148)),
            ("AFTER 6.167 s", frame(after, 148))]],
          "bow-shoulders-full.jpg", scale=.75)


if __name__ == "__main__":
    before, after = map(Path, sys.argv[1:])
    audit(before, after)
    sheets(before, after)
