"""Lay out the four presets at all five angles from the verification renders."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from verify_v9 import ANGLES, BG, CREDIT, EXPRESSIONS, HEAD, OUT, label, tile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    shape = (len(EXPRESSIONS) * len(ANGLES), 960, 640, 3)
    before, after = (
        np.memmap(args.work / f"v9-audit-v{n}.rgb", mode="r", dtype=np.uint8, shape=shape)
        for n in (8, 9)
    )
    page = Image.new("RGB", (1660, 1033), BG)
    draw = ImageDraw.Draw(page)
    label(draw, 15, 8, "瀬尾凪　5方向の表情比較　試作v8・v9", 29)
    label(draw, 15, 49, "各方向とも左がv8、右がv9", 18)
    for i, angle in enumerate(ANGLES):
        label(draw, 141 + i * 327, 82, f"{angle:+d}°", 20)
    for j, title in enumerate(EXPRESSIONS):
        y = 115 + j * 226
        label(draw, 15, y, title, 18)
        for i, _ in enumerate(ANGLES):
            frame = j * len(ANGLES) + i
            for k, images in enumerate((before, after)):
                x = 15 + i * 327 + k * 155
                pic = tile(Image.fromarray(images[frame]), HEAD, 154)
                page.paste(pic, (x, y + 31))
    label(draw, 15, 1008, CREDIT, 15)
    page.save(OUT / "five-angle-expressions-v8-v9.png", optimize=True)


if __name__ == "__main__":
    main()
