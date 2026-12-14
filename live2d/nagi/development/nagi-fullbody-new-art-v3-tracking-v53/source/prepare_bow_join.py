"""Remove the bow and idle seams by combining touching source bands."""
import argparse
import csv
import json
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs


def join(base, work, rows, active, exposure):
    name = "Body0000" if exposure == 0 else f"BowJoined53_{exposure}"
    image = Image.new("RGBA", (640, 1024))
    bands = [row for row in active if exposure in row[4]]
    seams = [row[2] for row in bands[1:]]
    if seams != ([646] if exposure == 0 else [357, 646]):
        raise ValueError(f"Unexpected body split positions for {exposure}: {bands}")
    end = None
    for source, x, y, _, held in bands:
        if end is not None and y != end:
            raise ValueError(f"Source bands overlap or have a gap at {exposure}: {y} != {end}")
        with Image.open(base / f"{source}.png") as band:
            image.alpha_composite(band.convert("RGBA"), (x, y))
            end = y + band.height
        held.remove(exposure)
    alpha = np.asarray(image.getchannel("A"))
    across = {y: int(np.count_nonzero((alpha[y - 1] >= 250) & (alpha[y] >= 250))) for y in seams}
    if not all(across.values()):
        raise ValueError(f"No near-opaque source pixels cross one of the joins at {exposure}")
    box = image.getbbox()
    image.crop(box).save(work / f"{name}.png", optimize=True)
    rows.append((name, *box[:2], 100, {exposure}))
    return across


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    motion = json.loads((DEV / "nagi-fullbody-new-art-v3-tracking-v52/runtime/motions/bow.motion3.json").read_text(encoding="utf-8"))
    exposures = motion["Curves"][0]["Segments"]
    if any(segment != 2 for segment in exposures[2::3]):
        raise ValueError("Expected stepped exposures")
    poses = sorted(set(exposures[1::3]))
    table = work / "sprites.csv"
    with table.open(newline="", encoding="ascii") as stream:
        rows = [(name, int(x), int(y), int(order), set(map(int, ids)))
                for name, x, y, order, *ids in csv.reader(stream)]
    active = [row for row in rows if row[3] == 100]
    proof = {pose: join(base, work, rows, active, pose) for pose in poses}
    with table.open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(
            (name, x, y, order, *sorted(ids)) for name, x, y, order, ids in rows if ids)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v52", "tracking-v53")
                    .replace("追従 v52", "追従 v53")
                    .replace('entry.name.startsWith("ExplainJoined47_")?18.0',
                             '(entry.name.startsWith("ExplainJoined47_") || '
                             'entry.name.startsWith("BowJoined53_"))?18.0'), encoding="utf-8")
    (work / "source-joins.json").write_text(json.dumps(proof, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
