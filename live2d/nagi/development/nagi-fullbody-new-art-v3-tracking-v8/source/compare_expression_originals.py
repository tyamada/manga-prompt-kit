"""Compare the v8 runtime against the face-turn and expression key drawings."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from preview_five_expressions import ANGLES, ROOT, render_expressions
from compare_originals import BG, audit, face_art, label, tracking, v5

OUT = ROOT / "preview"
EXPRESSION_ART = ("neutral", "thinking-100", "surprise-100", "relieved-100")
CREDIT = "瀬尾凪 / こまいろ日和 / CC BY 4.0"


def tile(im, box, width):
    x0, y0, x1, y1 = box
    return im.crop(box).resize(
        (width, round(width * (y1 - y0) / (x1 - x0))), Image.Resampling.LANCZOS
    )


def angle_sheet(neutral, previous):
    sheet = Image.new("RGB", (1240, 826), BG)
    draw = ImageDraw.Draw(sheet)
    label(draw, 16, 10, "瀬尾凪　顔向き原画v2と試作v8", 26)
    label(draw, 16, 47, "左から画面左・大、画面左・小、正面、画面右・小、画面右・大", 16)
    for y, caption in ((96, "原画v2"), (333, "試作v8"), (568, "重ね合わせ")):
        label(draw, 12, y + 4, caption, 15)
    report = []
    x0, y0, x1, y1 = audit.RECT
    for i, (angle, stem, frame, before) in enumerate(zip(
        ANGLES, audit.STEMS, neutral, previous, strict=True
    )):
        delta = np.abs(frame[y0:y1, x0:x1].astype(np.int16) - before[y0:y1, x0:x1])
        if delta.max() > 1:
            raise RuntimeError(f"Remeasure the v8 landmarks at {angle:+d} degrees")
        art = audit.aligned_reference(stem)
        model = Image.fromarray(frame)
        audit.CONTOURS[angle] = audit.CONTOURS[angle][0], v5.CONTOURS[angle]
        audit.EARS[angle] = audit.EARS[angle][0], v5.v4.ear.EARS[angle]
        data, masks = audit.measurements(angle, art, model)
        for landmark in data["contour"].values():
            landmark["v8_xy"] = landmark.pop("v2_xy")
        data["ears"]["v8"] = data["ears"].pop("v2")
        data["v5_face_crop_max_rgb_delta"] = int(delta.max())
        report.append(data)
        x = 112 + i * 222
        label(draw, x + 76, 73, f"{angle:+d}°", 18)
        sheet.paste(tile(art, audit.RECT, 212), (x, 96))
        sheet.paste(tile(model, audit.RECT, 212), (x, 333))
        sheet.paste(audit.overlay(art, model, angle, masks).resize(
            (212, 215), Image.Resampling.LANCZOS
        ), (x, 568))
    label(draw, 16, 796, "青緑　原画の耳・輪郭点　　朱　試作の耳・輪郭点　　" + CREDIT, 15)
    sheet.save(OUT / "five-angle-original-overlay.png", optimize=True)
    tracking.dump(OUT / "five-angle-original-measurements.json", report)


def expression_sheet(expressions, frames):
    width, height = 214, 232
    page = Image.new("RGB", (6 * width + 24, 4 * height + 125), BG)
    draw = ImageDraw.Draw(page)
    label(draw, 14, 7, "瀬尾凪　表情原画v2と試作v8の5方向", 26)
    label(draw, 14, 44, "表情原画は正面。正面の試作と直接照合し、左右は同じ表情の見え方を確認。", 17)
    columns = ("原画v2・正面", *(f"試作v8  {x:+d}°" for x in ANGLES))
    for col, caption in enumerate(columns):
        label(draw, 19 + col * width, 72, caption, 17)
    for row, (stem, expression) in enumerate(zip(EXPRESSION_ART, expressions, strict=True)):
        y = 101 + row * height
        label(draw, 15, y, expression[0], 17)
        raster = [face_art(stem), *(
            Image.fromarray(frame) for frame in frames[row * len(ANGLES):(row + 1) * len(ANGLES)]
        )]
        for col, im in enumerate(raster):
            page.paste(tile(im, audit.RECT, 196), (14 + col * width, y + 23))
    label(draw, 15, page.height - 21, CREDIT, 14)
    page.save(OUT / "five-angle-expression-originals.png", optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("cubism", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    expressions, frames = render_expressions(work, args.cubism)
    rows = [tracking.row(ParamAngleX=angle) for angle in ANGLES]
    previous = tracking.render(v5.ROOT / "runtime", rows, work, work, args.cubism, "v5-neutral-art-check")
    angle_sheet(frames[:len(ANGLES)], previous)
    expression_sheet(expressions, frames)


if __name__ == "__main__":
    main()
