"""Smooth the middle tip and the rear hair contour during the wave return."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("103")+"102")
sys.path.insert(0,str(OLD/"source"))
from prepare_v102 import ART, SCALE, ease, inputs, read_rgba, save_rgba, warp

# Per-cel bands follow the open spaces separating the three locks.
GUIDE_ROWS = (389,394,400,406,413,423)
MID_LIMITS = {
    50: ((217,217,219,220,221,224),(231,233,234,235,238,241)),
    51: ((212,212,212,212,213,218),(225,226,226.5,228,232,239)),
}
REAR_EDGES = {
    50: (233,235,237,240,244,246),
    51: (229,229,230,232,239,246),
}


def interpolate(y, values):
    return np.interp(y,GUIDE_ROWS,values).astype(np.float32)


def smooth_locks(cel, x0, y0, pose):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    left,right = (interpolate(y,guide) for guide in MID_LIMITS[pose])
    middle = ease((x-left)/2)*ease((right-x)/2)*ease((424-y)/5)
    if pose == 50:
        # Retreat the middle tip toward the position it reaches in the next cel.
        dy = 7.4*ease((y-389)/13)*middle
        dx = .8*ease((y-389)/12)*middle
        rear_shift = 4.2
    else:
        # Extend the next middle tip back toward its previous position.
        dy = -6.0*ease((y-389)/8)*middle
        dx = -.4*ease((y-389)/8)*middle
        rear_shift = -1.6

    # The lower rear edge moves separately from the middle tip. Preserve the
    # measured opening higher up by holding positions through y=389.
    rear_edge = interpolate(y,REAR_EDGES[pose])
    rear_band = ease((x-rear_edge+7)/4)*ease((rear_edge+14-x)/8)
    rear_end = 433 if pose == 50 else 413
    dx += rear_shift*rear_band*ease((y-391)/12)*ease((rear_end-y)/11)
    active = ((dx!=0)|(dy!=0)).astype(np.float32)
    return warp(cel,xx,yy,dx,dy,active)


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v102","tracking-v103")
                    .replace("追従 v102","追従 v103"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    for pose in MID_LIMITS:
        name,x,y = poses[pose][:3]
        filename = name+".png"
        save_rgba(work/filename,smooth_locks(read_rgba(base/filename),int(x),int(y),pose))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    prepare(args.base,args.work)
