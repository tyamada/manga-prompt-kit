"""Compare the seven greeting frames before and after the joint corrections."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

PREVIOUS = Path(__file__).resolve().parents[2] / "nagi-fullbody-new-art-v3-tracking-v132"
sys.path.insert(0, str(PREVIOUS / "joint-audit"))
from measure_joints import BG, ELBOW, ELBOW_INK, FRAMES, INK, WHOLE, WRIST_INK, draw_points, font, measure, paste


def compare(before, after, art, out):
    sequences = [
        np.memmap(work / f"compare/continuity-v{v}.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
        for work, v in ((before, 132), (after, 133))
    ]
    originals = [np.array(Image.open(art / f"f{f:03}.png").convert("RGB")) for f in (66, 72)]
    first, last = [measure(original) for original in originals]
    sheet = Image.new("RGB", (1748, 853), BG)
    pen = ImageDraw.Draw(sheet)
    pen.text((20, 13), "瀬尾凪「あいさつ」｜ひじ・手首の修正前後と原画", font=font(31), fill=INK)
    pen.text((20, 56), "上段 v132　下段 v133　両端は位置合わせ済み原画　いずれも同じ画角", font=font(17), fill=INK)
    rows = []

    def panel(picture, marker, left, top):
        paste(sheet, picture, WHOLE, left, top, 170, 121)
        draw_points(pen, marker, left, top)
        _, elbow, wrist, pale = marker
        pen.text((left, top + 124), f"ひじ y={elbow[1]} px", font=font(15), fill=ELBOW_INK)
        pen.text((left, top + 144), f"手首 y={wrist[1]:.1f} px", font=font(15), fill=WRIST_INK)
        paste(sheet, picture, ELBOW, left, top + 169, 160, 185)
        if pale[0]:
            px = left + (pale[3] - ELBOW[0]) * 160 / (ELBOW[2] - ELBOW[0])
            py = top + 169 + (pale[4] - ELBOW[1]) * 185 / (ELBOW[3] - ELBOW[1])
            pen.ellipse((px - 12, py - 20, px + 12, py + 20), outline="#e39300", width=3)

    for column, frame, art_image, marker in ((0, 66, originals[0], first), (8, 72, originals[1], last)):
        left = 19 + column * 192
        pen.text((left, 85), f"原画 F{frame:03}", font=font(19), fill=INK)
        panel(art_image, marker, left, 112)
        panel(art_image, marker, left, 467)

    for col, f in enumerate(FRAMES, 1):
        x, t = 19 + col * 192, (f - 66) / 6
        reference = [(1 - t) * np.array(a) + t * np.array(b) for a, b in zip(first[:3], last[:3], strict=True)]
        secs = (f - 15) / 30
        pen.text((x, 85), f"{secs:.3f}秒 F{f:03}", font=font(18), fill=INK)
        for i, sequence in enumerate(sequences):
            row = measure(sequence[f])
            panel(sequence[f], row, x, 112 + 355 * i)
            rows.append(["v132" if i == 0 else "v133", f, f"{secs:.3f}", *row[0], *row[1],
                         *row[2], *[round(float(item), 2) for point in reference for item in point], *row[3][:3]])
    pen.text((20, 829), "青緑＝肩側の袖地　桃＝ひじの袖の下端　茶＝手首の肌境目　黄＝ひじ内側の明部　瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(15), fill=INK)
    sheet.save(out / "joint-comparison.jpg", quality=96, subsampling=0)
    with (out / "joint-metrics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["source", "frame", "motion_s", "shoulder_x", "shoulder_y", "elbow_x", "elbow_y", "wrist_x", "wrist_y",
                         "ref_shoulder_x", "ref_shoulder_y", "ref_elbow_x", "ref_elbow_y", "ref_wrist_x", "ref_wrist_y",
                         "isolated_pale_px", "pale_width_px", "pale_height_px"])
        writer.writerows(rows)
    metrics = np.asarray([[*row[3:15], row[15]] for row in rows]).reshape(len(FRAMES), 2, 13)
    summary = {
        "elbow_mean_y_difference_px": np.round(np.abs(metrics[:, :, 3] - metrics[:, :, 9]).mean(axis=0), 3).tolist(),
        "elbow_max_y_difference_px": np.round(np.abs(metrics[:, :, 3] - metrics[:, :, 9]).max(axis=0), 3).tolist(),
        "elbow_max_consecutive_y_px": np.abs(np.diff(metrics[:, :, 3], axis=0)).max(axis=0).tolist(),
        "wrist_y_difference_at_1700_px": np.round(metrics[0, :, 5] - metrics[0, :, 11], 3).tolist(),
        "wrist_y_at_1900_px": metrics[-1, :, 5].tolist(),
        "wrist_y_at_1900_reference_px": float(metrics[-1, 1, 11]),
        "shoulder_x_max_change_px": float(np.abs(metrics[:, 0, 0] - metrics[:, 1, 0]).max()),
        "pale_pixels_at_1867_and_1900": metrics[-2:, :, 12].astype(int).tolist(),
        "shoulder_region_identical": bool(np.array_equal(sequences[0][66:73, 220:271, 231:280],
                                                         sequences[1][66:73, 220:271, 231:280])),
    }
    (out / "joint-verification.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("before", "after", "art", "out"):
        parser.add_argument(key, type=Path)
    compare(**vars(parser.parse_args()))
