"""Compare visible shoulder, elbow and wrist landmarks in the greeting."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

AUDIT = Path(__file__).resolve().parents[2] / "nagi-fullbody-new-art-v3-tracking-v131/upper-arm-audit"
sys.path.insert(0, str(AUDIT))
from measure import BG, INK, LEFT, RIGHT, SCAN_ROWS, font, sleeve_edge

FRAMES = range(66, 73)
WHOLE = (60, 222, 284, 381)
ELBOW = (212, 310, 269, 376)
SHOULDER_INK, ELBOW_INK, WRIST_INK = "#008697", "#ac295e", "#9e4c00"


def measure(image):
    shoulder = [int(sleeve_edge(image[SCAN_ROWS, LEFT:RIGHT])[0]), 245]

    # Approximate the lowest visible bend of the sleeve from the fabric band,
    # excluding the hand and the dark hair behind the elbow.
    r, g, b = image[344:379, 219:265].astype(np.int16).transpose(2, 0, 1)
    cloth = (r >= 144) & (g >= 121) & (b - g >= 9) & (b - r >= 3)
    row = np.flatnonzero(cloth.sum(axis=1) >= 4)[-1]
    elbow = [float(np.median(np.flatnonzero(cloth[row])) + 219), int(row + 344)]

    # The wrist proxy is the center of the skin edge facing the elbow.
    # It is measured from the largest hand skin region in the crop.
    r, g, b = image[216:336, 55:233].astype(np.int16).transpose(2, 0, 1)
    hand = (r - g > 13) & (r - b > 17) & (r > 135)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(np.uint8(hand))
    yy, xx = np.where(labels == 1 + stats[1:, -1].argmax())
    pixels = np.column_stack((xx + 55, yy + 216))
    direction = np.array([237, 368]) - pixels.mean(axis=0)
    direction /= np.linalg.norm(direction)
    along = pixels @ direction
    wrist = pixels[along >= along.max() - 4].mean(axis=0).round(1).tolist()

    r, g, b = image[322:346, 220:245].astype(np.int16).transpose(2, 0, 1)
    pale = (r >= 220) & (g >= 220) & (b >= 226) & (b - g <= 13) & (b - r <= 13)
    _, _, stats, centers = cv2.connectedComponentsWithStats(np.uint8(pale))
    # Count only enclosed islands large enough to be distinct from regular
    # fabric pixels. Large connected fabric regions meet the crop boundary.
    candidates = []
    for (left, top, width, height, count), center in zip(stats[1:], centers[1:], strict=True):
        if left > 0 and top > 0 and left + width < pale.shape[1] and top + height < pale.shape[0] and height >= 8 and width <= 5 and count >= 12:
            candidates.append((int(count), int(width), int(height), *(center + [220, 322]).round(1)))
    island = max(candidates, default=(0, 0, 0, 0, 0))
    return shoulder, elbow, wrist, island


def paste(board, image, crop, x, y, width, height):
    patch = Image.fromarray(image).crop(crop).resize((width, height), Image.Resampling.BICUBIC)
    board.paste(patch, (x, y))


def draw_points(pen, measures, x, y):
    for point, color in zip(measures[:3], (SHOULDER_INK, ELBOW_INK, WRIST_INK), strict=True):
        px = x + (point[0] - WHOLE[0]) * 170 / (WHOLE[2] - WHOLE[0])
        py = y + (point[1] - WHOLE[1]) * 121 / (WHOLE[3] - WHOLE[1])
        pen.ellipse((px - 4, py - 4, px + 4, py + 4), outline=color, width=2)
        pen.line((px - 2, py, px + 2, py), fill=color)
        pen.line((px, py - 2, px, py + 2), fill=color)


def audit(work, art, out):
    model = np.memmap(work / "compare/continuity-v132.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
    originals = [np.array(Image.open(art / f"f{f:03}.png").convert("RGB")) for f in (66, 72)]
    start, end = map(measure, originals)
    records = [("原画 F066", "art", 66, originals[0])]
    records.extend((f"{(f - 15) / 30:.3f}秒", "v132", f, model[f]) for f in FRAMES)
    records.append(("原画 F072", "art", 72, originals[1]))
    board = Image.new("RGB", (1750, 520), BG)
    pen = ImageDraw.Draw(board)
    pen.text((20, 12), "瀬尾凪 v132「あいさつ」｜肩・ひじ・手首の比較", font=font(29), fill=INK)
    pen.text((20, 50), "上段は同じ画角　下段はひじの内側を同じ位置で拡大", font=font(18), fill=INK)
    rows = []
    for i, (label, source, frame, image) in enumerate(records):
        x = 19 + i * 192
        m = measure(image)
        shoulder, elbow, wrist, island = m
        pen.text((x, 83), label, font=font(19), fill=INK)
        paste(board, image, WHOLE, x, 111, 170, 121)
        draw_points(pen, m, x, 111)
        paste(board, image, ELBOW, x, 284, 160, 185)
        if island[0]:
            px = x + (island[3] - ELBOW[0]) * 160 / (ELBOW[2] - ELBOW[0])
            py = 284 + (island[4] - ELBOW[1]) * 185 / (ELBOW[3] - ELBOW[1])
            pen.ellipse((px - 12, py - 20, px + 12, py + 20), outline="#e39300", width=3)
        pen.text((x, 240), f"ひじ下端 y={elbow[1]} px", font=font(16), fill=ELBOW_INK)
        pen.text((x, 261), f"手首 y={wrist[1]:.1f} px", font=font(16), fill=WRIST_INK)
        factor = (frame - 66) / 6
        ref = [np.array(a) * (1 - factor) + np.array(b) * factor
               for a, b in zip(start[:3], end[:3], strict=True)]
        rows.append([source, frame, f"{(frame - 15) / 30:.3f}", *shoulder, *elbow, *wrist,
                     *[round(float(v), 2) for point in ref for v in point],
                     *island[:3]])
    pen.text((20, 480), "青緑＝肩側の袖地の外縁　桃＝ひじ側の袖の下端　茶＝手首の肌境目　黄＝ひじ内側の明るい小片", font=font(16), fill=INK)
    pen.text((20, 502), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(15), fill=INK)
    out.mkdir(parents=True, exist_ok=True)
    board.save(out / "joint-comparison.jpg", quality=96, subsampling=0)
    with (out / "joint-metrics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["source", "frame", "motion_s", "shoulder_x", "shoulder_y", "elbow_sleeve_x",
                         "elbow_sleeve_y", "wrist_skin_x", "wrist_skin_y", "ref_shoulder_x", "ref_shoulder_y",
                         "ref_elbow_sleeve_x", "ref_elbow_sleeve_y", "ref_wrist_skin_x", "ref_wrist_skin_y",
                         "isolated_pale_px", "pale_width_px", "pale_height_px"])
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work", "art", "out"):
        parser.add_argument(name, type=Path)
    audit(**vars(parser.parse_args()))
