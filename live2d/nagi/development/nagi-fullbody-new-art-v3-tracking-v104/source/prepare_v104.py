"""Even out the rear lock's contour without moving the separate tips."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("104")+"103")
sys.path.insert(0,str(OLD/"source"))
from prepare_v103 import ART, SCALE, ease, inputs, read_rgba, save_rgba, warp

# Positions are measured in the fixed comparison camera. The offsets sample
# toward the interior above the tail and away from it below the bend.
ROWS = (391,395,401,407,411,415,419,423,427,431,437)
EDGE = {
    50: (234,234,234,237,240,240,241,243,244,246,247),
    51: (229,230,232,234,235,239,242,244,249,249,247),
}
SHIFT = {
    50: (0,1.1,3.3,4.7,5.0,2.7,.7,-1.7,-4.0,-2.5,0),
    51: (0,.6,1.7,2.2,2.1,1.1,.7,.4,.2,0,0),
}


def smooth_rear(cel, x0, y0, pose):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    edge = np.interp(y,ROWS,EDGE[pose]).astype(np.float32)
    shift = np.interp(y,ROWS,SHIFT[pose]).astype(np.float32)
    # Keep the full shift at the destination edge. Ease to zero in the
    # clear gap at its left and in the original rear-hair shading at its right.
    center = edge-shift
    left = np.minimum(edge,center)-3
    right = np.maximum(edge,center)+15
    band = ease((x-left)/2.5)*ease((right-x)/10)
    dx = shift*band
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v103","tracking-v104")
                    .replace("追従 v103","追従 v104"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    for pose in EDGE:
        name,x,y = poses[pose][:3]
        filename = name+".png"
        save_rgba(work/filename,smooth_rear(read_rgba(base/filename),int(x),int(y),pose))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
