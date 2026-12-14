"""Align the lower edge of the rear lock across the wave return."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("105")+"104")
sys.path.insert(0,str(OLD/"source"))
from prepare_v104 import ART, SCALE, ease, inputs, read_rgba, save_rgba

ROWS = (411,416,421,426,431,437)
# Position the donor contour halfway between each cel's existing root and
# the stable lower tip on the final return pose.
ALIGNMENT = {
    50: (2.0,1.4,1.1,.8,.35,0),
    51: (1.0,.8,.6,.35,.15,0),
}


def blend_lower_edge(cel, origin, donor, donor_origin, pose):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+origin[0])*SCALE+20,(yy+origin[1])*SCALE
    offset = np.interp(y,ROWS,ALIGNMENT[pose]).astype(np.float32)
    rx = x-offset
    contour = np.interp(y,ROWS,(233,238,241,247,249,248)).astype(np.float32)+offset

    premult = donor.copy()
    premult[...,:3] *= premult[...,3,None]
    sampled = cv2.remap(premult,(rx-20)/SCALE-donor_origin[0],
                        y/SCALE-donor_origin[1],cv2.INTER_LINEAR)
    original = cel.copy()
    original[...,:3] *= original[...,3,None]

    # Use one contour in the middle of the patch. At the top and bottom,
    # blend only where the original and the donor already meet.
    height = ease((y-410)/6)*ease((437-y)/6)
    band = ease((x-contour+9)/3)*ease((contour+12-x)/8)
    weight = height*band
    result = original+(sampled-original)*weight[...,None]
    np.divide(result[...,:3],result[...,3,None],out=result[...,:3],
              where=result[...,3,None]>1e-6)
    return np.where(weight[...,None]>0,result,cel)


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v104","tracking-v105")
                    .replace("追従 v104","追従 v105"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    donor_name,donor_x,donor_y = poses[52][:3]
    donor = read_rgba(base/(donor_name+".png"))
    for pose in ALIGNMENT:
        name,x,y = poses[pose][:3]
        filename = name+".png"
        image = blend_lower_edge(read_rgba(base/filename),(int(x),int(y)),
                                 donor,(int(donor_x),int(donor_y)),pose)
        save_rgba(work/filename,image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    prepare(args.base,args.work)
