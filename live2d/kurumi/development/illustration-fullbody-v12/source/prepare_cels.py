"""Use the drawn frames as cels, with translation and one scale per source size."""
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEVELOPMENT = Path(__file__).resolve().parents[2]
POSES = DEVELOPMENT / "pose-reference-v2"
GROUND = 3450
CENTER = 793
SHOE_OVERLAP_TOP = 102
SHOE_FIXED_FROM = 76
SHOE_EDGE_FADE = 12


def cut(source, box):
    rgb = np.asarray(source.crop(box))
    possible_background = (rgb.min(axis=2) > 218) & (np.ptp(rgb, axis=2) < 38)
    _, labels = cv2.connectedComponents(possible_background.astype(np.uint8), connectivity=4)
    foreground = labels != labels[0, 0]
    pale = (rgb.min(axis=2) > 241) & (np.ptp(rgb, axis=2) < 14)
    _, holes, stats, _ = cv2.connectedComponentsWithStats(pale.astype(np.uint8))
    for label in range(1, len(stats)):
        if 3 <= stats[label, cv2.CC_STAT_AREA] <= 500:
            foreground[holes == label] = False
    ys, xs = np.where(foreground)
    left, top, right, bottom = xs.min() - 1, ys.min() - 1, xs.max() + 2, ys.max() + 2
    rgba = np.dstack((rgb, foreground.astype(np.uint8) * 255))
    rgba[~foreground] = 0
    return Image.fromarray(rgba[top:bottom, left:right]), left + box[0], top + box[1]


def shoe_anchors(source, box):
    data = np.asarray(source.crop(box))
    darkest = data.max(axis=2) < 132
    bottom_zone = int(len(darkest) * .85)
    sole = np.flatnonzero(darkest[bottom_zone:].any(axis=1))[-1] + bottom_zone
    shoe_row = sole - (7 if len(darkest) < 600 else 10)
    pixels = np.flatnonzero(darkest[shoe_row])
    runs = np.split(pixels, np.where(np.diff(pixels) > 16)[0] + 1)
    min_span = 8 if len(darkest) < 600 else 16
    shoes = [points for points in runs if len(points) > min_span]
    if len(shoes) != 2:
        raise ValueError(f"Could not identify two shoes in cell {box}")
    centers = [float(points.mean()) + box[0] for points in shoes]
    return (centers[0] + centers[1]) / 2, sole + box[1], centers[1] - centers[0]


def register_idle_foot_layer(art, manifest, output, index, x, y, sole, midpoint, scale, span):
    """Use the neutral cel's shoes as the common lower layer for idle poses."""
    overlap = sole - y - SHOE_OVERLAP_TOP
    fixed = sole - y - SHOE_FIXED_FROM
    if index == 5:
        foot_name = "KurumiIdleShoes"
        shoe_layer = np.array(art.crop((0, overlap, art.width, art.height)))
        fade_in = np.linspace(0, 1, SHOE_EDGE_FADE)[:, None]
        shoe_layer[:SHOE_EDGE_FADE, :, 3] = np.rint(shoe_layer[:SHOE_EDGE_FADE, :, 3] * fade_in)
        Image.fromarray(shoe_layer).save(output / f"{foot_name}.png")
        manifest.append(f"IdleShoes\t0\t{foot_name}\t{CENTER+(x-midpoint)*scale:.3f}\t"
                        f"{GROUND-SHOE_OVERLAP_TOP*scale:.3f}\t{scale:.6f}\t{span:.2f}")
    upper = np.array(art.crop((0, 0, art.width, fixed)))
    fade_start = overlap + SHOE_EDGE_FADE
    fade_out = np.linspace(1, 0, fixed - fade_start)[:, None]
    upper[fade_start:fixed, :, 3] = np.rint(upper[fade_start:fixed, :, 3] * fade_out)
    return Image.fromarray(upper)


def add_sheet(output, manifest, path, category, start, rows, columns, scale, selected=None):
    with Image.open(path) as handle:
        source = handle.convert("RGB")
    index = start
    for top, bottom in zip(rows, rows[1:]):
        for column, (left, right) in enumerate(zip(columns, columns[1:])):
            if selected is not None and column not in selected:
                continue
            box = (left + 3, top + 3, right - 3, bottom - 3)
            art, x, y = cut(source, box)
            midpoint, sole, span = shoe_anchors(source, box)
            if category == "Pose" and 5 <= index <= 10:
                art = register_idle_foot_layer(art, manifest, output, index, x, y, sole,
                                              midpoint, scale, span)
            name = f"Kurumi{category}{index}"
            art.save(output / f"{name}.png")
            manifest.append(f"{category}\t{index}\t{name}\t{CENTER+(x-midpoint)*scale:.3f}\t"
                            f"{GROUND+(y-sole)*scale:.3f}\t{scale:.6f}\t{span:.2f}")
            index += 1


def main(output):
    manifest = []
    for start, path, selection in (
        (1, POSES / "guts.png", None), (5, POSES / "idle-right.png", None),
        (9, DEVELOPMENT / "pose-reference-v3/idle-left.png", (1, 3)),
        (11, POSES / "greeting.png", None),
    ):
        add_sheet(output, manifest, path, "Pose", start, (0, 1024), (0, 384, 768, 1152, 1536),
                  3380 / 995, selection)
    add_sheet(output, manifest, DEVELOPMENT / "pose-reference-v1/expressions.png", "Expression", 1,
              (0, 508, 1024), (0, 520, 990, 1536), 3380 / 480)
    (output / "cels.tsv").write_text("\n".join(manifest) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
