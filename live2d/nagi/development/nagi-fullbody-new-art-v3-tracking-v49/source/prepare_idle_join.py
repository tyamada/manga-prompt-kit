"""Join the two idle layers touching at the sleeve and back-hair seam."""
import argparse
import csv
from pathlib import Path
import sys
from shutil import copyfile

from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs, source_cel


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v48", "tracking-v49")
                    .replace("追従 v48", "追従 v49"), encoding="utf-8")
    table = work / "sprites.csv"
    with table.open(newline="", encoding="ascii") as stream:
        rows = [(name, int(x), int(y), int(order), tuple(map(int, exposures)))
                for name, x, y, order, *exposures in csv.reader(stream)]
    pixels, bands = source_cel(rows, base, 0)
    if set(bands) != {"Body0000", "Body0001"}:
        raise ValueError(f"Unexpected idle artwork: {bands}")

    # Body0000 already uses the root. Keep that parent so the joined artwork
    # retains the coordinate system of both original bands and the legs.
    joined = Image.fromarray(pixels, "RGBA")
    box = joined.getbbox()
    joined.crop(box).save(work / "Body0000.png", optimize=True)
    retained = [(name, x, y, order, *exposures)
                for name, x, y, order, exposures in rows if name not in bands]
    with table.open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows([("Body0000", *box[:2], 100, 0), *retained])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
