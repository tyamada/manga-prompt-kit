"""Restore the outer hair tip on the wave return using the adjoining pose."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("100")+"99")
sys.path.insert(0,str(OLD/"source"))
from prepare_v99 import ART, SCALE, ease, inputs, read_rgba, save_rgba


def restore_tip(cel, origin, reference, reference_origin):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+origin[0])*SCALE+20,(yy+origin[1])*SCALE
    rows = (369,379,389,398,410)
    shift = np.interp(y,rows,(3.3,3.0,2.1,1.5,1.5)).astype(np.float32)
    next_x = x-shift
    next_y = 369+(y-369)*.96

    # Sample only the outer lock from the next pose. The cutoff follows the
    # transparent channel between this lock and the adjacent lock.
    edge = np.interp(next_y,rows,(209.8,209.5,208.5,210.,223.))
    donor_weight = (1-ease((next_x-edge)/1.8)).astype(np.float32)
    premult = reference.copy()
    premult[...,:3] *= premult[...,3,None]
    donor = cv2.remap(premult,(next_x-20)/SCALE-reference_origin[0],
                     next_y/SCALE-reference_origin[1],cv2.INTER_LINEAR)
    donor *= donor_weight[...,None]

    # Keep the shared root and the neighboring lock with the original cel.
    boundary = np.interp(y,rows,(213.8,213.1,211.1,219.,228.))
    vertical = ease((y-366)/10)*ease((416-y)/5)
    weight = (vertical*(1-ease((x-boundary)/1.6))
              *ease((x-199)/3)).astype(np.float32)[...,None]
    current = cel.copy()
    current[...,:3] *= current[...,3,None]
    mixed = current*(1-weight)+donor*weight
    np.divide(mixed[...,:3],mixed[...,3,None],out=mixed[...,:3],
              where=mixed[...,3,None]>1e-6)
    return np.where(weight>0,mixed,cel)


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v99","tracking-v100")
                    .replace("追従 v99","追従 v100"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    name,x,y = poses[51][:3]
    next_name,next_x,next_y = poses[52][:3]
    filename = name+".png"
    image = restore_tip(read_rgba(base/filename),(int(x),int(y)),
                        read_rgba(base/(next_name+".png")),(int(next_x),int(next_y)))
    save_rgba(work/filename,image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    prepare(args.base,args.work)
