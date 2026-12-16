"""Blend a faint seam in the sleeve fabric without changing the hair or alpha."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v148/source"))
from prepare_v148 import ART, ARTS, adjust, copy_inputs, rgb, write_json

HEIGHTS = [327, 330, 333, 337, 342, 345]
GUIDES = {
    86: (253, 252, 251.4, 251.4, 251.4, 251.2),
    87: (253, 252.5, 251.7, 251.6, 251.7, 251.9),
    88: (253, 253, 252.2, 252, 252, 252),
}
STRENGTH = {86: .24, 87: .44, 88: .16}


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v148.csv", delimiter=",")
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
    value = java.read_text(encoding="utf-8").replace("tracking-v148", "tracking-v149").replace("追従 v148", "追従 v149")
    java.write_text(value, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"guide_y_px": HEIGHTS, "edits": edits})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
