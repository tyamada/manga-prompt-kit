"""Blend a faint seam in the sleeve fabric without changing the hair or alpha."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v141/source"))
from prepare_v141 import ART, ARTS, SCALE, copy_inputs, rgb, write_json

FRAME = 71
# The render still has a shallow trough at (240, 335) and (240, 336).
# This column is the main texture contribution to those rendered pixels.
TEXTURE_COLUMN = 167
TEXTURE_ROWS = slice(308, 311)


def adjust(source):
    result = source.copy()
    cloth = result[TEXTURE_ROWS, TEXTURE_COLUMN]
    assert np.all(cloth[:, 0] >= 210) and np.all(cloth[:, 3] >= 240)
    cloth[:, :3] = (cloth[:, :3].astype(np.int16) + 3).clip(0, 255)
    return result


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    schedule = np.loadtxt(base / "compare/continuity-v141.csv", delimiter=",")
    plates = {
        int(row[-1]): (row[0], int(row[1]), int(row[2]))
        for row in csv.reader((base / "sprites.csv").read_text(encoding="utf-8").splitlines())
        if row[0].startswith("WaveJoined19_")
    }
    name, _, _ = plates[int(round(schedule[FRAME, 0]))]
    path = work / f"{name}.png"
    with Image.open(path) as image:
        source = np.array(image.convert("RGBA"))
    result = adjust(source)
    Image.fromarray(result).save(path, optimize=True)
    java = work / "TrackingModel.java"
    value = java.read_text(encoding="utf-8").replace("tracking-v141", "tracking-v142").replace("追従 v141", "追従 v142")
    java.write_text(value, encoding="utf-8")
    (out / "preview").mkdir(parents=True, exist_ok=True)
    write_json(out / "preview/edits.json", {"frame": FRAME, "sprite": name, "texture_column": TEXTURE_COLUMN,
                "texture_rows": list(range(TEXTURE_ROWS.start, TEXTURE_ROWS.stop)), "rgb_delta": 3})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
