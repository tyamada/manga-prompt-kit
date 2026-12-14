"""Measure the cuff, cloth folds, and hair in the wave-04 return frame."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "nagi-fullbody-phase-2-5" / "source"))
from compare_baseline import body_image, exterior, model_mask, pair_measures

CLOTH = {"cuff": (208, 310, 230, 324), "forearm": (217, 332, 244, 353)}
HAIR_ROWS = range(374, 431, 4)
HEIGHT, WIDTH = 960, 640
FRAME = 51


def render_frames(raw):
    return np.memmap(raw, dtype="uint8", mode="r").reshape((-1, HEIGHT, WIDTH, 3))


def hair_edge(frame):
    region = frame[list(HAIR_ROWS), 181:255].astype("int16")
    r, g, b = region.transpose(2, 0, 1)
    is_hair = (r < 125) & (b - r > 3)
    return [int(np.flatnonzero(row)[0] + 181) if row.any() else None for row in is_hair]


def measure(reference, frames):
    frame = frames[FRAME]
    ref_edge = hair_edge(reference)
    edge = hair_edge(frame)
    errors = [abs(x - y) for x, y in zip(ref_edge, edge, strict=True)
              if x is not None and y is not None]
    cloth = {}
    for region, (x0, y0, x1, y1) in CLOTH.items():
        pixels = frame[y0:y1, x0:x1].astype("int16")
        base = reference[y0:y1, x0:x1].astype("int16")
        cloth[region] = round(float(np.abs(pixels - base).mean()), 2)
    # The adjacent-frame value includes intentional sleeve and hair motion.
    steps = frames[46:60, 309:425, 181:269].astype("int16")
    return {"cloth_mean_abs_rgb": cloth,
            "hair_left_edge_px": edge,
            "hair_mean_abs_distance_px": round(float(np.mean(errors)), 2),
            "hair_max_abs_distance_px": max(errors),
            "hair_rows_with_both_edges": len(errors),
            "lower_arm_and_hair_edge": pair_measures(exterior(model_mask(reference)),
                exterior(model_mask(frame)), (182, 313, 269, 430)),
            "sleeve_hair_adjacent_rgb_max_mean": round(float(
                np.abs(np.diff(steps, axis=0)).mean(axis=(1, 2, 3)).max()), 2)}


def main(work):
    original = np.asarray(body_image("wave-04")[0])
    record = {"frame_at_30fps": FRAME, "cloth_regions_xyxy_px": CLOTH,
              "hair_rows": list(HAIR_ROWS), "original_hair_left_edge_px": hair_edge(original)}
    for version in ("v26", "v27"):
        record[version] = measure(original, render_frames(work / f"wave-entry-{version}.rgb"))
    (ROOT / "preview" / "wave-04-sleeve-hair.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    main(parser.parse_args().work)
