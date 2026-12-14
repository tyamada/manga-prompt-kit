"""Smooth the small projecting edge of the rear lock underneath the elbow."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v110/source"))
from prepare_v110 import ART, SCALE, ease, inputs

POSES = (*range(27, 36), *range(51, 58))


def smooth_edge(cel, origin, frame):
    y, x = np.mgrid[:cel.shape[0], :cel.shape[1]].astype(np.float32)
    x, y = (x + origin[0])*SCALE + 20, (y + origin[1])*SCALE
    # Connect the clean edge above and below the short jutting tip.
    boundary = np.interp(y, [387, 389, 391, 394, 397, 400, 402],
                         [223.3, 224.5, 225.5, 226.9, 228.8, 230.2, 231.2])
    if 32 <= frame <= 35 or frame >= 51:
        boundary -= .9
    strip = ease((x-213.5)/3) * ease((y-388)/3) * ease((401-y)/3)
    dark_hair = 1-ease((cel[..., 1]-.48)/.18)
    coverage = ease((boundary-x+.75)/1.55) * strip * dark_hair
    out = cel.copy()
    out[..., 3] *= 1-coverage
    return out


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    with (base / "turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for file in [*inputs(base), ART, "ThinkBrow.png", "bow-ear-offsets.csv", "bow-lid-ink.csv",
                 *(f"{part}{i}.png" for part in ("ThinkSkin", "ThinkBrowExtension") for i in indices)]:
        copyfile(base / file, work / file)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v110", "tracking-v111")
                    .replace("追従 v110", "追従 v111"), encoding="utf-8")
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        origins = {name: (int(x), int(y)) for name, x, y, *_ in csv.reader(stream)}
    for frame in POSES:
        # The extended-palm hold repeats cel 104 before the return starts.
        number = frame + (68 if frame < 36 else 54)
        name = f"ExplainJoined47_{number:03}"
        source = base / f"{name}.png"
        cel = np.asarray(Image.open(source).convert("RGBA"), dtype=np.float32)/255
        image = smooth_edge(cel, origins[name], frame)
        Image.fromarray(np.rint(image*255).astype(np.uint8)).save(work / source.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
