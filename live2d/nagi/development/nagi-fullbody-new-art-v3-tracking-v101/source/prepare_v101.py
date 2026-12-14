"""Smooth the exposed hair between the wave key and the return pose."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("101")+"100")
sys.path.insert(0,str(OLD/"source"))
from prepare_v100 import ART, SCALE, ease, inputs, read_rgba, save_rgba


def interpolate(y, rows, values):
    return np.interp(y,rows,values).astype(np.float32)


def warp(cel, xx, yy, dx, dy, weight):
    premult = cel.copy()
    premult[...,:3] *= premult[...,3,None]
    moved = cv2.remap(premult,xx+dx/SCALE,yy+dy/SCALE,cv2.INTER_LINEAR)
    result = premult+(moved-premult)*weight[...,None]
    np.divide(result[...,:3],result[...,3,None],out=result[...,:3],
              where=result[...,3,None]>1e-6)
    return np.where(weight[...,None]>0,result,cel)


def return_hair(cel, x0, y0, pose):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    if pose == 50:
        # Shorten the outer taper slightly as it swings out from under the
        # sleeve. Leave the point where the sleeve covers the root fixed.
        rows = (373,385,395,407,420)
        outer_right = interpolate(y,rows,(220,222,223,228,236))
        weight = ease((y-371)/12)*ease((431-y)/5)*(1-ease((x-outer_right)/2))
        weight *= ease((x-207)/5)
        cel = warp(cel,xx,yy,interpolate(y,rows,(0,.7,1.8,2.4,2.8)),
                   interpolate(y,rows,(0,.7,2.7,5.2,5.2)),weight)

        # Open a narrow slit in the overlap one image earlier. It follows the
        # groove already painted in the original hair and widens toward the tips.
        rows = (372,380,390,399,405,410,415,425,433)
        left = interpolate(y,rows,(234,233,232,231.8,231.7,230,225,225,229))
        right = interpolate(y,rows,(234,234.7,237,240,243,246,247,247.5,246))
        gap = ease((x-left)/1.25)*ease((right-x)/1.25)
        gap *= ease((y-372)/8)*ease((433-y)/5)
        # Occlusion is confined to dark hair; preserve the sleeve and its fringe.
        hair = 1-ease((cel[...,:3].max(axis=2)-.53)/.23)
        cel[...,3] *= 1-gap*np.maximum(hair,ease((y-400)/10))
        return cel

    # Delay the middle strand's retreat by a small amount on the next cel,
    # keeping it between the opening pose and the 1.87-second pose.
    rows = (370,380,391,403,413)
    left = interpolate(y,rows,(215.5,215,213,209.5,214))
    right = interpolate(y,rows,(233,231,229,226,225))
    weight = ease((x-left)/2)*ease((right-x)/2)*ease((y-370)/10)*ease((416-y)/4)
    return warp(cel,xx,yy,interpolate(y,rows,(0,-.6,-1.25,-1.6,-1.6)),
                interpolate(y,rows,(0,-1.4,-4.1,-5.8,-5.8)),weight)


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v100","tracking-v101")
                    .replace("追従 v100","追従 v101"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    for pose in (50,51):
        name,x,y = poses[pose][:3]
        filename = name+".png"
        save_rgba(work/filename,return_hair(read_rgba(base/filename),int(x),int(y),pose))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    prepare(args.base,args.work)
