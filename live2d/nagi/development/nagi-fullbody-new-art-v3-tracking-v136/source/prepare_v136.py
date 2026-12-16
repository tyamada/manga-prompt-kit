"""Blend a faint seam in the sleeve fabric without changing the hair or alpha."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v135/source"))
from prepare_v135 import ART, ARTS, SCALE, copy_inputs, rgb, smooth, write_json

HEIGHTS = [327, 331, 335, 339, 343, 347]
GUIDES = {
    71: (237, 239, 240, 240, 239, 237),
    72: (234, 236, 237, 237, 234, 231),
    73: (232, 234, 235, 236, 233, 229),
    74: (231, 232, 233, 233, 233, 231),
    75: (229, 230, 231, 232, 232, 229),
    76: (228, 229, 229, 230, 229, 227),
}
STRENGTH = {71: .46, 72: .93, 73: .56, 74: .36, 75: .24, 76: .18}


def adjust(source, x, y, guide, strength):
    iy, ix = np.mgrid[:source.shape[0], :source.shape[1]].astype(np.float32)
    gx = (ix + x) * SCALE + 20
    gy = (iy + y) * SCALE
    center = np.interp(gy[:, 0], HEIGHTS, guide)[:, None]
    color = source[..., :3].astype(np.float32)
    red = color[..., 0]
    alpha = source[..., 3]
    cloth = (red >= 186) & (alpha >= 220)
    # Use clean fabric to estimate the underlying tone without pulling
    # the dark hair or the nearby intentional fold into the estimate.
    reliable = (red >= 217) & (red <= 232) & (alpha >= 240)
    def blur(pixels):
        return cv2.GaussianBlur(pixels, (0, 0), 2.6 / SCALE, sigmaY=1.35 / SCALE)
    count = blur(np.float32(reliable))
    tone = blur(color * reliable[..., None]) / np.maximum(count[..., None], 1e-5)
    distance = cv2.distanceTransform(np.uint8(cloth), cv2.DIST_L2, 5) * SCALE
    area = (1 - smooth((np.abs(gx - center) - .9) / 3.2))
    area *= smooth((gy - 327) / 3.0) * (1 - smooth((gy - 343.2) / 3.6))
    weight = strength * area * smooth((distance - .9) / 1.25) * smooth((count - .15) / .32)
    lift = np.clip(tone[..., 0] - red, 0, 6)
    change = (tone - color) * (lift / np.maximum(tone[..., 0] - red, 1))[..., None]
    result = source.copy()
    result[..., :3] = np.uint8(np.rint(np.clip(color + np.clip(change, -3, 6) * weight[..., None], 0, 255)))
    return result


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v135.csv", delimiter=",")
    plates = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((base / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    edits = []
    for frame, guide in GUIDES.items():
        name, x, y = plates[int(round(schedule[frame, 0]))]
        path = work / f"{name}.png"
        with Image.open(path) as image:
            source = np.array(image.convert("RGBA"))
        result = adjust(source, x, y, guide, STRENGTH[frame])
        assert np.array_equal(source[..., 3], result[..., 3])
        Image.fromarray(result).save(path, optimize=True)
        edits.append({"frame": frame, "sprite": name, "center_x_px": guide,
                      "changed_texels": int(np.count_nonzero(np.any(source != result, axis=2)))})
    java = work / "TrackingModel.java"
    value = java.read_text(encoding="utf-8").replace("tracking-v135", "tracking-v136").replace("追従 v135", "追従 v136")
    java.write_text(value, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"guide_y_px": HEIGHTS, "edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
