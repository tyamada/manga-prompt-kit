"""Carry the rear lock's highlight through the wave without moving its edge."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("106")+"105")
sys.path.insert(0,str(OLD/"source"))
from prepare_v105 import ART, SCALE, ease, inputs, read_rgba, save_rgba
from prepare_v98 import HEIGHT, WIDTH, HOLD

STRENGTH = {50:(.84,.72),51:(.45,.28)}


def shade_lock(cel, origin, reference, pose):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+origin[0])*SCALE+20,(yy+origin[1])*SCALE
    # Sample the composed color because the pale line in the following
    # pose is partly visible through the texture at this position.
    ref = cv2.remap(reference,x,y,cv2.INTER_LINEAR)
    highlight_amount, stray_amount = STRENGTH[pose]
    # Carry the small highlight inside the rear lock through the two cels.
    highlight = ease((x-245)/4)*ease((259-x)/5)
    highlight *= ease((y-405)/6)*ease((424-y)/4)*highlight_amount
    # Ease the bright patch on the neighboring ridge as the lock moves.
    stray = ease((x-233)/5)*ease((247-x)/4)
    stray *= ease((y-406)/4)*ease((419-y)/4)*stray_amount
    opaque = ease((cel[...,3]-.70)/.25)
    foreground = 1-ease((ref.mean(axis=2)-.72)/.14)
    weight = np.maximum(highlight,stray)*opaque*foreground
    cel[...,:3] += (ref-cel[...,:3])*weight[...,None]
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v105","tracking-v106")
                    .replace("追従 v105","追従 v106"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    rendered = np.memmap(base/"v105-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    reference = rendered[HOLD+56].astype(np.float32)/255
    for pose in STRENGTH:
        name,x,y = poses[pose][:3]
        filename = name+".png"
        image = shade_lock(read_rgba(base/filename),(int(x),int(y)),reference,pose)
        save_rgba(work/filename,image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    prepare(args.base,args.work)
