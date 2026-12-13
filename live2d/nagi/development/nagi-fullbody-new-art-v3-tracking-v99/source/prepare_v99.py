"""Clean the pale edge of the exposed hair strand during the wave return."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("99")+"98")
sys.path.insert(0,str(OLD/"source"))
from prepare_v98 import ART, SCALE, ease, inputs, read_rgba, save_rgba, window

# The main key is deliberately excluded. These guides follow the thin
# outer strand in the two poses in which its lighter edge was visible.
GUIDES = {
    51: (1., (203,365,215,404), (203,386,229,413)),
    52: (.43, (199,376,212,410), (198,393,223,418)),
}


def hair_edge(cel,x0,y0,pose):
    strength,strand_box,tail_box = GUIDES[pose]
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    alpha = cel[...,3]
    rgb = cel[...,:3]
    dark = np.max(rgb,axis=2)<.58
    strand = window(x,y,strand_box,5)*dark
    tail = window(x,y,tail_box,5)*dark

    # Match the existing solid strand's hue at the adjacent root.
    core = (alpha>.78)&dark&(x>strand_box[0])&(x<strand_box[2]+3)&(y>351)&(y<382)
    if not core.any():
        raise ValueError(f"Could not find the solid hair near pose {pose}")
    color = np.median(rgb[core],axis=0)
    diluted = ease((.79-alpha)/.48)*ease(alpha/.20)
    rgb += (color-rgb)*(strand*diluted*strength*.58)[...,None]
    # Keep a narrow antialias fringe and remove only low-coverage remnants.
    faint = ease((.43-alpha)/.37)
    mid_edge = ease((alpha-.07)/.68)
    shaped = alpha+(mid_edge-alpha)*strand*strength*.33
    cel[...,3] = np.clip(shaped*(1-tail*faint*strength*.79),0,1)
    return cel


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [r[0] for r in csv.reader(stream)]
    for name in [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
                 *(f"{part}{index}.png" for part in ("ThinkSkin","ThinkBrowExtension") for index in indices)]:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v98","tracking-v99")
                    .replace("追従 v98","追従 v99"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    for pose in GUIDES:
        name,x,y = poses[pose][:3]
        file = name+".png"
        save_rgba(work/file,hair_edge(read_rgba(base/file),int(x),int(y),pose))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
