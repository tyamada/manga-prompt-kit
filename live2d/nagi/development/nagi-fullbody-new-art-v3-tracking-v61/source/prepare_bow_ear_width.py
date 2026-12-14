"""Match the visible width of the bow's ears to the approved drawing."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs

# The source-coordinate pivots are the rendered skin centroids at cel 162,
# converted back through the crop, scale and v60 placement.
PIVOTS = (271.23, 373.42)
TARGET_WIDTHS = (.735, .690)
STRENGTHS = ((154, 0.0), (162, 1.0), (164, .90), (170, 0.0))


def strength_at(exposure):
    for (start, low), (end, high) in zip(STRENGTHS, STRENGTHS[1:]):
        if start <= exposure <= end:
            t = (exposure - start) / (end - start)
            return low + (high - low) * t * t * (3 - 2 * t)
    return 0.0


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    with (base / "bow-ear-offsets.csv").open(newline="", encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    if not all(len(row) == 4 for row in rows):
        raise ValueError("Expected v60 bow ear offsets")
    with (work / "bow-ear-offsets.csv").open("w", newline="", encoding="ascii") as stream:
        writer = csv.writer(stream)
        for row in rows:
            strength = strength_at(int(row[0]))
            writer.writerow([*row, *(1 - strength * (1 - width) for width in TARGET_WIDTHS)])

    java = work / "TrackingModel.java"
    source = java.read_text(encoding="utf-8").replace("tracking-v60", "tracking-v61")
    source = source.replace("追従 v60", "追従 v61")
    marker = '                    if(side.equals("R"))xy[j]-=.8f*(1-(float)bow[3])/.20f;'
    if source.count(marker) != 1:
        raise ValueError("Cannot locate v60 ear placement")
    source = source.replace(marker,
                            f'                    float pivotX=side.equals("R")?{PIVOTS[0]}f:{PIVOTS[1]}f;\n'
                            '                    xy[j]=pivotX+(xy[j]-pivotX)*(float)bow[4+col/2];\n'
                            + marker)
    java.write_text(source, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
