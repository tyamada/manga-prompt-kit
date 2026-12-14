"""Cover the entire motion-selector range in the face-feature warp grid."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v111/source"))
from prepare_v111 import ART, inputs


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    with (base / "turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for name in [*inputs(base), ART, "ThinkBrow.png", "bow-ear-offsets.csv", "bow-lid-ink.csv",
                 *(f"{part}{i}.png" for part in ("ThinkSkin", "ThinkBrowExtension") for i in indices)]:
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    source = java.read_text(encoding="utf-8")
    source = source.replace("tracking-v111", "tracking-v112").replace("追従 v111", "追従 v112")
    start = source.index("    CDeformerGuid turnFeature(")
    end = source.index("    void run()", start)
    block = source[start:end]
    before = "frame.setKeys(new ArrayList<>(List.of(0f,.49f,.51f,1f)));"
    after = ("var frameKeys = List.of(0f,.49f,.51f,1f,pose.values().get(pose.values().size()-1));\n"
             "        frame.setKeys(new ArrayList<>(frameKeys));")
    if block.count(before) != 1 or block.count("j<4") != 1:
        raise ValueError("The v111 face-feature grid could not be identified.")
    block = block.replace(before, after).replace("j<4", "j<frameKeys.size()")
    java.write_text(source[:start] + block + source[end:], encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
