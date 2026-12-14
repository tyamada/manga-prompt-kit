"""Match the softer 1.80-second highlight to the following wave return cels."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("107")+"106")
sys.path.insert(0,str(OLD/"source"))
from prepare_v106 import ART, SCALE, HEIGHT, WIDTH, HOLD, ease, inputs, read_rgba, save_rgba


def match_highlight(cel, origin, reference):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+origin[0])*SCALE+20,(yy+origin[1])*SCALE
    target = cv2.remap(reference,x,y,cv2.INTER_LINEAR)
    horizontal = ease((x-245)/4)*ease((259-x)/4)
    vertical = ease((y-405)/6)*ease((424-y)/5)
    # Preserve the opacity and keep the already-matched edge out of the edit.
    interior = ease((cel[...,3]-.78)/.18)*(1-ease((target.mean(axis=2)-.72)/.14))
    weight = .83*horizontal*vertical*interior
    cel[...,:3] += (target-cel[...,:3])*weight[...,None]
    return cel


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for name in [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
                 *(f"{part}{i}.png" for part in ("ThinkSkin","ThinkBrowExtension") for i in indices)]:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v106","tracking-v107")
                    .replace("追従 v106","追従 v107"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        name,x,y = next(row[:3] for row in csv.reader(stream) if row[0]=="WaveJoined19_050")
    rendered = np.memmap(base/"v106-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    reference = rendered[HOLD+55:HOLD+57].mean(axis=0,dtype=np.float32)/255
    filename = name+".png"
    cel = read_rgba(base/filename)
    alpha = cel[...,3].copy()
    result = match_highlight(cel,(int(x),int(y)),reference)
    if not np.array_equal(alpha,result[...,3]):
        raise ValueError("The highlight edit changed the source opacity")
    save_rgba(work/filename,result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
