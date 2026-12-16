"""Soften the detached short trace as the sleeve passes in front of the hair."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v149/source"))
from prepare_v149 import ART, ARTS, copy_inputs, rgb, write_json
from prepare_v148 import SCALE

# The centers follow the detached dot on the sleeve fabric as the arm returns.
DOTS = {86: (249.0, 341.8, .46), 87: (250.0, 342.0, .36)}


def soften_dot(source, left, top, cx, cy, strength):
    y, x = np.indices(source.shape[:2], dtype=np.float32)
    x = (x + left) * SCALE + 20
    y = (y + top) * SCALE
    color = source[..., :3].astype(np.float32)
    red = color[..., 0]
    alpha = source[..., 3]
    cloth = (red >= 207) & (red <= 235) & (alpha >= 242)

    def blur(data):
        return cv2.GaussianBlur(data, (0, 0), 1.65 / SCALE, sigmaY=1.7 / SCALE)

    count = blur(cloth.astype(np.float32))
    tone = blur(color * cloth[..., None]) / np.maximum(count[..., None], 1e-5)
    distance = cv2.distanceTransform((alpha >= 235).astype(np.uint8), cv2.DIST_L2, 5) * SCALE
    radius = ((x - cx) / 1.85) ** 2 + ((y - cy) / 2.1) ** 2
    weight = strength * np.maximum(1 - radius, 0) ** 2
    weight *= (red >= 135) & (red < 218) & (distance >= 1.5) & (count >= .23)
    result = source.copy()
    correction = np.clip(tone - color, 0, 54) * weight[..., None]
    result[..., :3] = np.rint(color + correction).astype(np.uint8)
    return result


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v149.csv", delimiter=",")
    sprites = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((base / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    edits = []
    for frame, (cx, cy, strength) in DOTS.items():
        name, x, y = sprites[int(round(schedule[frame, 0]))]
        path = work / f"{name}.png"
        with Image.open(path) as image:
            source = np.array(image.convert("RGBA"))
        result = soften_dot(source, x, y, cx, cy, strength)
        assert np.array_equal(source[..., 3], result[..., 3])
        changed = int(np.count_nonzero(np.any(source != result, axis=2)))
        assert changed
        Image.fromarray(result).save(path, optimize=True)
        edits.append({"frame": frame, "sprite": name, "dot_center_px": [cx, cy],
                      "changed_texels": changed})
    java = work / "TrackingModel.java"
    value = java.read_text(encoding="utf-8").replace("tracking-v149", "tracking-v150").replace("追従 v149", "追従 v150")
    java.write_text(value, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
