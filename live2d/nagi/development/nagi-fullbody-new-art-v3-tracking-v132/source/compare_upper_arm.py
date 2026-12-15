"""Verify the seven upper-sleeve frames against art and make a comparison sheet."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

PREVIOUS = Path(__file__).resolve().parents[2] / "nagi-fullbody-new-art-v3-tracking-v131"
sys.path.insert(0, str(PREVIOUS / "upper-arm-audit"))
from measure import ART_LINE, BG, FRAMES, INK, LEFT, MODEL_LINE, RIGHT, SCAN_ROWS, font, paste_panel, sleeve_edge


def compare(before, after, art, out):
    before_rgb, after_rgb = [
        np.memmap(work / f"compare/continuity-v{version}.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
        for work, version in ((before, 131), (after, 132))
    ]
    refs = [np.array(Image.open(art / f"f{frame:03}.png").convert("RGB")) for frame in (66, 72)]
    first, last = (sleeve_edge(ref[SCAN_ROWS, LEFT:RIGHT]) for ref in refs)
    board = Image.new("RGB", (1728, 676), BG)
    draw = ImageDraw.Draw(board)
    draw.text((20, 12), "瀬尾凪「あいさつ」1.700〜1.900秒｜上腕袖の修正前後", font=font(30), fill=INK)
    draw.text((20, 56), "上段 v131　下段 v132　両端は位置合わせ済み原画", font=font(18), fill=INK)
    for col, frame, original, edge in ((0, 66, refs[0], first), (8, 72, refs[1], last)):
        x = 20 + col * 190
        draw.text((x, 87), f"原画 F{frame:03}", font=font(20), fill=INK)
        paste_panel(board, original, x, 118)
        paste_panel(board, original, x, 389, ((edge, ART_LINE),))
    rows = []
    for col, frame in enumerate(FRAMES, 1):
        x = 20 + col * 190
        t = (frame - FRAMES.start) / (len(FRAMES) - 1)
        ref = (1 - t) * first + t * last
        old, new = [sleeve_edge(clip[frame, SCAN_ROWS, LEFT:RIGHT]) for clip in (before_rgb, after_rgb)]
        old_diff, new_diff = old - ref, new - ref
        secs = (frame - 15) / 30
        draw.text((x, 87), f"{secs:.3f}秒  F{frame:03}", font=font(18), fill=INK)
        for offset, clip, edge, diff in ((118, before_rgb, old, old_diff), (389, after_rgb, new, new_diff)):
            paste_panel(board, clip[frame], x, offset, ((ref, ART_LINE), (edge, MODEL_LINE)))
            draw.text((x, offset + 239), f"y260: {diff[3]:+.1f} px", font=font(16), fill=INK)
        rows.append([frame, f"{secs:.3f}", *ref.round(3), *old, *new,
                     round(float(np.abs(old_diff).mean()), 3), round(float(np.abs(new_diff).mean()), 3)])
    draw.text((20, 653), "青緑＝原画の袖地の外縁（途中5コマは両端からの補間）　桃＝モデル　瀬尾凪 / こまいろ日和 / CC BY 4.0",
              font=font(15), fill=INK)
    board.save(out / "upper-arm-comparison.jpg", quality=96, subsampling=0)
    with (out / "upper-arm-metrics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["frame", "motion_s", *[f"{group}_x_y{y}" for group in ("reference", "v131", "v132") for y in SCAN_ROWS],
                         "v131_mean_abs_px", "v132_mean_abs_px"])
        writer.writerows(rows)
    values = np.array([r[2:17] for r in rows]).reshape(-1, 3, len(SCAN_ROWS))
    shifts = values[:, 1:] - values[:, :1]
    summary = {
        "mean_abs_px": np.round(np.abs(shifts).mean(axis=(0, 2)), 3).tolist(),
        "max_abs_px": np.round(np.abs(shifts).max(axis=(0, 2)), 3).tolist(),
        "maximum_consecutive_motion_y260_px": np.abs(np.diff(values[:, 1:, 3], axis=0)).max(axis=0).tolist(),
        "motion_frames": FRAMES.stop - FRAMES.start,
        "differences_outside_upper_arm": {
            "ankles_and_below_identical": bool(np.array_equal(before_rgb[:, 835:], after_rgb[:, 835:])),
            "below_y295_in_greeting_identical": bool(np.array_equal(before_rgb[:105, 295:], after_rgb[:105, 295:])),
            "other_motion_frames_identical": bool(np.array_equal(before_rgb[96:], after_rgb[96:])),
        },
    }
    (out / "upper-arm-verification.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("before", "after", "art", "out"):
        parser.add_argument(item, type=Path)
    compare(**vars(parser.parse_args()))
