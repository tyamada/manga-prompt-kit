"""Compare the outlines and facial features of the v8 render with original art v2."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from compare_expression_originals import (
    ANGLES, BG, CREDIT, EXPRESSION_ART, OUT, audit, face_art, label,
    render_expressions, tile, tracking,
)

HEAD = (226, 41, 419, 209)
FEATURES = (262, 113, 387, 188)
FRONT_FEATURES = (276, 113, 368, 185)
HAIR_ROWS = (80, 115, 150)


def hair_color(image):
    r, g, b = np.asarray(image.crop(HEAD), dtype=np.int16).transpose(2, 0, 1)
    # In this crop Nagi's dark blue-purple hair is separated from skin and backdrop.
    return (r < 130) & (b < 171) & (b - r >= 7) & (b - g >= 6)


def hair_edges(mask):
    edges = {}
    for y in HAIR_ROWS:
        x = np.flatnonzero(mask[y - HEAD[1]]) + HEAD[0]
        if len(x):
            edges[str(y)] = [int(x[0]), int(x[-1])]
    return edges


def silhouette_span(mask):
    # Fill between the outermost hair pixels on each row to compare just the sides.
    return np.maximum.accumulate(mask, axis=1) & np.maximum.accumulate(mask[:, ::-1], axis=1)[:, ::-1]


def hair_overlay(art, model, a_mask, m_mask):
    a_mask, m_mask = silhouette_span(a_mask), silhouette_span(m_mask)
    canvas = np.asarray(Image.blend(art.crop(HEAD), model.crop(HEAD), .5), dtype=np.float32).copy()
    for mask, color in ((a_mask & ~m_mask, (0, 151, 147)), (m_mask & ~a_mask, (230, 81, 45))):
        canvas[mask] = canvas[mask] * .28 + np.asarray(color) * .72
    return Image.fromarray(canvas.astype(np.uint8)).resize((224, 195), Image.Resampling.LANCZOS)


def contours(originals, models):
    page = Image.new("RGB", (1270, 740), BG)
    draw = ImageDraw.Draw(page)
    label(draw, 15, 9, "瀬尾凪　5方向の顔・髪の輪郭", 27)
    label(draw, 15, 47, "原画と試作を固定画角で比較。下段は髪の外縁の差。", 17)
    for y, caption in ((94, "原画v2"), (297, "試作v8"), (500, "髪の差")):
        label(draw, 12, y + 4, caption, 16)
    report = []
    for i, (angle, art, model) in enumerate(zip(ANGLES, originals, models, strict=True)):
        x = 96 + i * 233
        label(draw, x + 85, 70, f"{angle:+d}°", 18)
        a_mask, m_mask = hair_color(art), hair_color(model)
        for y, im in ((94, art), (297, model)):
            page.paste(tile(im, HEAD, 224), (x, y))
        page.paste(hair_overlay(art, model, a_mask, m_mask), (x, 500))
        report.append({"angle_x": angle, "original_hair_color_outer_x": hair_edges(a_mask),
                       "v8_hair_color_outer_x": hair_edges(m_mask)})
    label(draw, 16, 713, "青緑　原画側にはみ出す外縁　　朱　試作側にはみ出す外縁　　" + CREDIT, 15)
    page.save(OUT / "face-hair-outline-originals.png", optimize=True)
    tracking.dump(OUT / "hair-outline-scanlines.json", report)


def feature_panel(originals, models, expressions, frames):
    page = Image.new("RGB", (1236, 910), BG)
    draw = ImageDraw.Draw(page)
    label(draw, 15, 9, "瀬尾凪　目・眉・鼻・口の拡大比較", 27)
    label(draw, 15, 48, "顔向き原画　5方向", 18)
    for i, (angle, art, model) in enumerate(zip(ANGLES, originals, models, strict=True)):
        x = 98 + i * 225
        label(draw, x + 76, 78, f"{angle:+d}°", 18)
        page.paste(tile(art, FEATURES, 216), (x, 105))
        page.paste(tile(model, FEATURES, 216), (x, 243))
    for y, caption in ((105, "原画v2"), (243, "試作v8")):
        label(draw, 12, y + 7, caption, 16)
    label(draw, 15, 415, "表情原画　正面の決め形", 18)
    for i, (stem, exp) in enumerate(zip(EXPRESSION_ART, expressions, strict=True)):
        x = 98 + i * 279
        label(draw, x + 4, 449, exp[0], 17)
        page.paste(tile(face_art(stem), FRONT_FEATURES, 250), (x, 477))
        frontal = Image.fromarray(frames[i * len(ANGLES) + ANGLES.index(0)])
        page.paste(tile(frontal, FRONT_FEATURES, 250), (x, 680))
    for y, caption in ((477, "原画v2"), (680, "試作v8")):
        label(draw, 12, y + 7, caption, 16)
    label(draw, 15, 887, CREDIT, 14)
    page.save(OUT / "face-features-originals.png", optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("cubism", type=Path)
    args = parser.parse_args()
    expressions, frames = render_expressions(args.work.resolve(), args.cubism)
    originals = [audit.aligned_reference(stem) for stem in audit.STEMS]
    models = [Image.fromarray(frame) for frame in frames[:len(ANGLES)]]
    contours(originals, models)
    feature_panel(originals, models, expressions, frames)


if __name__ == "__main__":
    main()
