"""Ease the lateral travel of the exposed locks during the wave return."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("102")+"101")
sys.path.insert(0,str(OLD/"source"))
from prepare_v101 import ART, SCALE, ease, inputs, read_rgba, save_rgba, warp

# Inverse sampling offsets. The two cels share the sideways displacement
# while the preceding key and the following return pose remain fixed.
OFFSETS = {50:3.35, 51:-2.15}


def ease_sideways(cel, x0, y0, pose):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    horizontal = ease((x-194)/9)*ease((258-x)/16)
    vertical = ease((y-367)/17)*ease((440-y)/16)
    # Advect the hair and the clear space between locks together. The weight
    # tapers to zero at the root and where the correction rejoins the rear hair.
    dx = OFFSETS[pose]*horizontal*vertical
    return warp(cel,xx,yy,dx,np.zeros_like(dx),(dx!=0).astype(np.float32))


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v101","tracking-v102")
                    .replace("追従 v101","追従 v102"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    for pose in OFFSETS:
        name,x,y = poses[pose][:3]
        filename = name+".png"
        save_rgba(work/filename,ease_sideways(read_rgba(base/filename),int(x),int(y),pose))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    prepare(args.base,args.work)
