"""Blend a faint seam in the sleeve fabric without changing the hair or alpha."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v147/source"))
from prepare_v147 import ART, ARTS, SCALE, copy_inputs, rgb, smooth, write_json

HEIGHTS = [327, 330, 333, 337, 342, 345]
GUIDES = {
    86: (253, 252, 251.4, 251.4, 251.4, 251.2),
    87: (253, 252.5, 251.7, 251.6, 251.7, 251.9),
    88: (253, 253, 252.2, 252, 252, 252),
    89: (253, 253, 252.5, 252, 252, 252),
}
STRENGTH = {86: .38, 87: .43, 88: .17, 89: .13}


def adjust(source, x, y, guide, strength, max_lift):
    iy, ix = np.mgrid[:source.shape[0], :source.shape[1]].astype(np.float32)
    gx = (ix + x) * SCALE + 20
    gy = (iy + y) * SCALE
    center = np.interp(gy[:, 0], HEIGHTS, guide)[:, None]
    color = source[..., :3].astype(np.float32)
    red = color[..., 0]
    alpha = source[..., 3]
    cloth = alpha >= 225
    # Use clean fabric to estimate the underlying tone without pulling
    # the dark hair or the nearby intentional fold into the estimate.
    reliable = (red >= 217) & (red <= 232) & (alpha >= 240)

    def blur(pixels):
        return cv2.GaussianBlur(pixels, (0, 0), 2.55 / SCALE, sigmaY=1.95 / SCALE)

    count = blur(np.float32(reliable))
    tone = blur(color * reliable[..., None]) / np.maximum(count[..., None], 1e-5)
    distance = cv2.distanceTransform(np.uint8(cloth), cv2.DIST_L2, 5) * SCALE
    area = (1 - smooth((np.abs(gx - center) - .9) / 1.85))
    area *= smooth((gy - 327) / 5.5) * (1 - smooth((gy - 341.8) / 3.0))
    weight = strength * area * smooth((distance - 1.4) / 1.0) * smooth((count - .15) / .32)
    lift = np.clip(tone[..., 0] - red, 0, max_lift)
    change = (tone - color) * (lift / np.maximum(tone[..., 0] - red, 1))[..., None]
    result = source.copy()
    result[..., :3] = np.uint8(np.rint(np.clip(color + np.clip(change, -2, max_lift) * weight[..., None], 0, 255)))
    return result


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v147.csv", delimiter=",")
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
        result = adjust(source, x, y, guide, STRENGTH[frame], 40 if frame == 86 else 22)
        assert np.array_equal(source[..., 3], result[..., 3])
        Image.fromarray(result).save(path, optimize=True)
        edits.append({"frame": frame, "sprite": name, "center_x_px": guide,
                      "changed_texels": int(np.count_nonzero(np.any(source != result, axis=2)))})
    java = work / "TrackingModel.java"
    value = java.read_text(encoding="utf-8").replace("tracking-v147", "tracking-v148").replace("追従 v147", "追従 v148")
    java.write_text(value, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"guide_y_px": HEIGHTS, "edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
