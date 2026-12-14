"""Join the two touching sleeve and hair bands in each explanation exposure."""
import argparse
import csv
import sys
from pathlib import Path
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v46", "tracking-v47")
                    .replace("追従 v46", "追従 v47")
                    .replace("double step=entry.y<115?11.0:24.0;",
                             "double step=entry.name.startsWith(\"ExplainJoined47_\")"
                             "?18.0:(entry.y<115?11.0:24.0);"), encoding="utf-8")
    table = work / "sprites.csv"
    with table.open(newline="", encoding="ascii") as stream:
        rows = [
            (name, int(x), int(y), int(order), tuple(map(int, exposures)))
            for name, x, y, order, *exposures in csv.reader(stream)
        ]

    # The body cels for this motion follow immediately after greeting's 72 cels.
    used = set()
    replacements = []
    for exposure in range(73, 130):
        sprite, names = source_cel(rows, base, exposure)
        used.update(names)
        image = Image.fromarray(sprite)
        box = image.getbbox()
        name = f"ExplainJoined47_{exposure:03d}"
        image.crop(box).save(work / f"{name}.png", optimize=True)
        replacements.append((name, *box[:2], 100, exposure))

    retained = [(name, x, y, order, *exposures) for name, x, y, order, exposures in rows
                if name not in used]
    assert len(used) == 114
    with table.open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(retained + replacements)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
