"""Compare seven greeting frames against the two registered endpoint drawings."""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FRAMES = range(66, 73)
SCAN_ROWS = np.arange(245, 266, 5)
LEFT, RIGHT = 226, 258
CROP = (207, 218, 275, 312)
SCALE = 2.5
BG = "#f2f4f8"
INK = "#172438"
ART_LINE = "#008697"
MODEL_LINE = "#b6256a"


def sleeve_edge(image, first_x=LEFT):
    """Return the first four-pixel run of purple sleeve fabric per scanline."""
    r, g, b = image.astype(np.int16).transpose(2, 0, 1)
    cloth = (b - g >= 7) & (b - r >= 4) & (r >= 110)
    return np.array([
        first_x + next(i for i in range(len(row) - 3) if row[i:i + 4].all())
        for row in cloth
    ])


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", size)


def paste_panel(board, image, left, top, lines=()):
    w, h = CROP[2] - CROP[0], CROP[3] - CROP[1]
    tile = Image.fromarray(image).crop(CROP)
    board.paste(tile.resize((round(w * SCALE), round(h * SCALE)), Image.Resampling.BICUBIC),
                (left, top))
    draw = ImageDraw.Draw(board)
    for positions, color in lines:
        dots = [(left + (x - CROP[0]) * SCALE, top + (y - CROP[1]) * SCALE)
                for x, y in zip(positions, SCAN_ROWS, strict=True)]
        draw.line(dots, fill=color, width=3)
        for x, y in dots:
            draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=color)


def audit(work, previous, art, output):
    clip, before = [
        np.memmap(path / f"compare/continuity-v{version}.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
        for path, version in ((work, 131), (previous, 130))
    ]
    controls = np.loadtxt(work / "compare/continuity-v131.csv", delimiter=",")
    plates = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((work / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    originals = [np.array(Image.open(art / f"f{f:03}.png").convert("RGB")) for f in (66, 72)]
    limit = slice(LEFT, RIGHT)
    original_edges = [sleeve_edge(im[SCAN_ROWS, limit]) for im in originals]
    board = Image.new("RGB", (1728, 704), BG)
    draw = ImageDraw.Draw(board)
    draw.text((20, 10), "瀬尾凪 v131「あいさつ」 1.700〜1.900秒｜画面左の上腕袖", font=font(29), fill=INK)
    draw.text((20, 51), "上段：元の描画　下段：同じ位置で輪郭を重ねた拡大", font=font(17), fill=INK)
    draw.text((20, 627), "青緑＝原画の袖地の外縁（途中の5コマは両端からの線形補間）", font=font(17), fill=ART_LINE)
    draw.text((20, 652), "桃＝v131の袖地の外縁　＋は画面右（胴側）への差　座標は640×960 pxの全身画面", font=font(17), fill=MODEL_LINE)
    draw.text((20, 679), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(15), fill=INK)

    for column, frame, original, edge in ((0, 66, originals[0], original_edges[0]),
                                          (8, 72, originals[1], original_edges[1])):
        left = 20 + column * 190
        draw.text((left, 81), f"原画 F{frame:03}", font=font(19), fill=INK)
        paste_panel(board, original, left, 110)
        paste_panel(board, original, left, 355, ((edge, ART_LINE),))

    metrics = []
    # Sample the individual source sprites before Cubism draws them.
    grid_y, grid_x = np.meshgrid(SCAN_ROWS.astype(np.float32),
                                 np.arange(LEFT, RIGHT, dtype=np.float32), indexing="ij")
    for col, frame in enumerate(FRAMES, 1):
        ratio = (frame - FRAMES.start) / (len(FRAMES) - 1)
        ref = original_edges[0] * (1 - ratio) + original_edges[1] * ratio
        rendered = sleeve_edge(clip[frame, SCAN_ROWS, limit])
        delta = rendered - ref
        seconds = (frame - 15) / 30
        selector = int(round(controls[frame, 0]))
        name, x, y = plates[selector]
        rgba = np.array(Image.open(work / f"{name}.png").convert("RGBA"), dtype=np.float32)
        sampled = cv2.remap(rgba, (grid_x - 20) / .9375 - x, grid_y / .9375 - y, cv2.INTER_LINEAR)
        alpha = sampled[..., 3:] / 255
        plate = sleeve_edge(sampled[..., :3] * alpha + (1 - alpha) * [244, 245, 248])
        l, t, r, b = CROP
        previous_delta = np.count_nonzero(np.any(clip[frame, t:b, l:r] != before[frame, t:b, l:r], axis=2))
        metrics.append([frame, f"{seconds:.3f}", selector, name, *ref.round(3), *rendered, *plate,
                        round(float(np.median(delta)), 3), round(float(delta.max()), 3), previous_delta])
        left = 20 + col * 190
        draw.text((left, 81), f"{seconds:.3f}秒  F{frame:03}", font=font(18), fill=INK)
        paste_panel(board, clip[frame], left, 110)
        paste_panel(board, clip[frame], left, 355, ((ref, ART_LINE), (rendered, MODEL_LINE)))
        draw.text((left, 595), f"y260: {delta[3]:+.1f} px", font=font(16), fill=INK)

    output.mkdir(parents=True, exist_ok=True)
    board.save(output / "frame-overlay.jpg", quality=96, subsampling=0)
    with (output / "edge-metrics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["frame", "motion_s", "selector", "source_sprite",
                         *[f"{name}_x_y{y}" for name in ("reference", "render", "sprite") for y in SCAN_ROWS],
                         "median_render_minus_reference_px", "max_render_minus_reference_px",
                         "pixels_different_from_v130_in_crop"])
        writer.writerows(metrics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("work", "previous", "art", "output"):
        parser.add_argument(arg, type=Path)
    audit(**vars(parser.parse_args()))
