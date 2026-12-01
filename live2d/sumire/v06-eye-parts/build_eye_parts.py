"""Prepare Sumire's independent iris and aperture layers from the v01 facial artwork."""

import argparse
from hashlib import sha256
import importlib.util
import math
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "sumire-v01-face-parts-mouth-fix.psd"
SOURCE_HASH = "19754dd36eb29b5f0908af77b6b6dd9196d233a8708cd18f06ff1af2d7c1353a"
CANVAS = (1086, 1448)

# Coordinates inside the two source eye layers. R/L are the character's sides.
EYES = {
    "03_Eye_R_Open": (
        "R", (62, 39, 21.5, 23.0), (36, 86),
        [(25, 34), (33, 28), (43, 23), (58, 21), (73, 22), (83, 26),
         (91, 33), (90, 42), (86, 51), (79, 57), (70, 59), (53, 59),
         (42, 55), (33, 50), (28, 43)],
        [(23, 43, 81), (27, 42, 82), (32, 41, 83), (40, 41, 83),
         (44, 42, 83), (48, 44, 82), (52, 47, 80), (54, 48, 78),
         (56, 51, 77), (57, 52, 74), (58, 53, 69)],
    ),
    "04_Eye_L_Open": (
        "L", (51.5, 40, 21.8, 24.0), (28, 81),
        [(25, 34), (32, 27), (42, 24), (55, 22), (65, 23), (75, 27),
         (86, 34), (92, 40), (86, 48), (77, 54), (66, 59), (55, 60),
         (46, 61), (36, 59), (28, 50), (25, 44)],
        [(25, 33, 70), (28, 32, 71), (32, 31, 72), (40, 30, 72),
         (44, 30, 71), (48, 31, 70), (52, 33, 67), (56, 36, 65),
         (58, 38, 62), (59, 40, 61), (60, 48, 59)],
    ),
}


def load_helper(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rgba_offset(x, y, width):
    return (y * width + x) * 4


def inside_ellipse(x, y, shape):
    cx, cy, rx, ry = shape
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1


def split_eye(original, width, height, shape, samples, aperture, contour, inside):
    mask = bytearray(len(original))
    receiver = bytearray(original)
    iris = bytearray(len(original))
    visible_by_column = {}
    footprint = {}
    for (start, l0, r0), (end, l1, r1) in zip(contour, contour[1:]):
        for y in range(start, end + 1):
            t = (y - start) / (end - start)
            footprint[y] = (round(l0 + t * (l1 - l0)), round(r0 + t * (r1 - r0)))
    for y in range(height):
        for x in range(width):
            iris_left, iris_right = footprint.get(y, (width, -1))
            inside_iris = iris_left <= x <= iris_right
            if not inside_iris and not inside(x + 0.5, y + 0.5, aperture):
                continue
            index = rgba_offset(x, y, width)
            mask[index:index + 4] = b"\xff\xff\xff\xff"
            if not inside_iris:
                continue
            iris[index:index + 4] = original[index:index + 4]
            visible_by_column.setdefault(x, []).append(y)
            left, right = samples
            near_y = min(46, max(33, y))
            blend = min(1, max(0, (x - left) / (right - left)))
            shadow = max(0, 1 - (y - contour[0][0]) / 5)
            for channel in range(3):
                a = original[rgba_offset(left, near_y, width) + channel]
                b = original[rgba_offset(right, near_y, width) + channel]
                # The patch sits under the iris and only shows on gaze offsets.
                white = a * (1 - blend) + b * blend
                lash = original[rgba_offset(x, contour[0][0] - 2, width) + channel]
                receiver[index + channel] = round(white * (1 - shadow) + lash * shadow)
    for x, rows in visible_by_column.items():
        for y in range(height):
            index = rgba_offset(x, y, width)
            if not mask[index + 3] and inside_ellipse(x, y, shape) and not iris[index + 3]:
                if y < rows[0]:
                    # Extend the dark iris under the lid without copying the catchlight.
                    edge_y = min(rows[-1], rows[0] + 9)
                else:
                    edge_y = min(rows, key=lambda r: abs(r - y))
                edge = rgba_offset(x, edge_y, width)
                iris[index:index + 4] = original[edge:edge + 4]
    return receiver, iris, mask


def render_eye(base, iris, mask, width, height, dx=0, dy=0):
    output = bytearray(base)
    for y in range(max(0, dy), min(height, height + dy)):
        for x in range(max(0, dx), min(width, width + dx)):
            target = rgba_offset(x, y, width)
            source = rgba_offset(x - dx, y - dy, width)
            if mask[target + 3] and iris[source + 3]:
                output[target:target + 4] = iris[source:source + 4]
    return output


def save_rgba_png(path, size, pixels):
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgba",
        "-video_size", f"{size[0]}x{size[1]}", "-i", "-",
        "-vf", "scale=iw*3:ih*3:flags=neighbor", "-frames:v", "1", str(path),
    ], input=pixels, check=True)


def paste(canvas, stride, bounds, layer):
    top, left, bottom, right = bounds
    width = right - left
    for y in range(top, bottom):
        target = rgba_offset(left, y, stride)
        source = rgba_offset(0, y - top, width)
        canvas[target:target + width * 4] = layer[source:source + width * 4]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    data = SOURCE.read_bytes()
    if sha256(data).hexdigest() != SOURCE_HASH:
        raise ValueError("Unexpected source PSD revision")

    sys.dont_write_bytecode = True
    body_tool = load_helper(HERE.parent / "v05-rig-preparation/build_full_body_psd.py", "body_tool")
    psd_tool = load_helper(HERE.parents[1] / "nagi/development/front-separation/build_draft.py", "psd_tool")
    psd_tool.WIDTH, psd_tool.HEIGHT = CANVAS
    neutral = bytearray(math.prod(CANVAS) * 4)
    layers = []
    hidden = []
    panel_width, panel_height = 116, 75
    sheet = bytearray(panel_width * 2 * panel_height * 3 * 4)
    for name, bounds, original in body_tool.read_raw_layers(data):
        if name not in EYES:
            continue
        top, left, bottom, right = bounds
        width, height = right - left, bottom - top
        side, shape, samples, aperture, contour = EYES[name]
        base, iris, mask = split_eye(original, width, height, shape, samples, aperture, contour, psd_tool.inside)
        if render_eye(base, iris, mask, width, height) != original:
            raise ValueError(f"Neutral eye reconstruction differs: {side}")
        paste(neutral, CANVAS[0], bounds, original)
        mask_name = f"Eye_{side}_ApertureMask"
        hidden.append(mask_name)
        # Import the complete iris separately, then assign the aperture as its clipping mask.
        names = [f"Eye_{side}_Iris", mask_name, f"Eye_{side}_ScleraAndLashes"]
        layers.extend((n, bounds, p) for n, p in zip(names, (iris, mask, base)))
        for row, (dx, dy) in enumerate(((0, 0), (-6, 2), (6, -2))):
            rendered = render_eye(base, iris, mask, width, height, dx, dy)
            if row and rendered == original:
                raise ValueError(f"Iris did not move: {side}")
            panel_top = row * panel_height
            panel_left = 0 if side == "R" else panel_width
            paste(sheet, panel_width * 2,
                  (panel_top, panel_left, panel_top + height, panel_left + width), rendered)
    psd = output / "sumire-gaze-source.psd"
    psd_tool.write_psd(psd, neutral, layers, hidden)
    if body_tool.read_raw_layers(psd.read_bytes()) != layers:
        raise ValueError("PSD layer read-back differs")
    save_rgba_png(output / "sumire-gaze-check.png", (panel_width * 2, panel_height * 3), sheet)
    print(f"{len(layers)} layers; both neutral eyes match byte-for-byte")


if __name__ == "__main__":
    main()
