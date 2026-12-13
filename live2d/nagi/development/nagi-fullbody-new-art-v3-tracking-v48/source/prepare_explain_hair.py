"""Recover the opening between the two back-hair locks under the right elbow."""
import argparse
import csv
from pathlib import Path
import sys
from shutil import copyfile

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs

ART = DEV / "nagi-fullbody-new-art-v3/art/explain-03.png"
WEIGHTS = {100: .15, 101: .32, 102: .55, 103: .80, 104: 1., 105: .80,
           106: .59, 107: .40, 108: .23, 109: .09}


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v47", "tracking-v48")
                    .replace("追従 v47", "追従 v48"), encoding="utf-8")
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {r[0]: r for r in csv.reader(stream)}
    art = np.array(Image.open(ART).convert("RGBA"))
    # Follow the opening in the adopted art, including its narrow exit by the skirt.
    y, x = np.mgrid[409:457, 230:255]
    center = np.interp(y, [409, 416, 425, 433, 440, 449, 452, 455, 457],
                       [238.8, 239.1, 240.1, 241.7, 243.3, 246.4, 246.2, 245.1, 244.8])
    edge = abs(x - center)
    original = art[409:457, 230:255, 3].astype(float) / 255
    exit_widen = .48 * ease((y - 443) / 7)
    core = ease((edge - .74 - exit_widen) / 1.0)
    support = ease((2.8 - edge) / 1.13) * ease((y - 409)/6) * ease((457-y)/2)
    target = np.minimum(original, core)
    for exposure, amount in WEIGHTS.items():
        name = f"ExplainJoined47_{exposure:03d}"
        _, left, top, _, *_ = rows[name]
        left, top = int(left), int(top)
        path = work / (name + ".png")
        sprite = np.array(Image.open(path).convert("RGBA"))
        tile = sprite[409-top:457-top, 230-left:255-left, 3]
        source = tile.astype(float)/255
        # Attenuate opacity in the existing opening and at its exit; keep the ink outside it.
        tile[:] = np.rint(255 * (source + np.minimum(target-source, 0)*support*amount)).astype("uint8")
        Image.fromarray(sprite, "RGBA").save(path, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
