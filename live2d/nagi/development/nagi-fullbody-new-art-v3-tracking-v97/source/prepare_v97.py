"""Soften the lower elbow shadow while retaining the sleeve contour."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("97")+"96")
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v94/source"))
from prepare_v94 import ART, FRAME, HEIGHT, HOLD, POSE, SCALE, WIDTH, ease, inputs, read_rgba, remap, save_rgba
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v88/source"))
from prepare_v88 import hand_coordinates, lavender, read_sprite

def shade_band(x,y):
    """Taper over the shade just inside the lower, rounded edge of the sleeve."""
    curve = np.interp(x[0],(209,216,222,228,234,240,246,253),
                       (342,348,353,357,359,359,355,347)).astype(np.float32)[None,:]
    return (ease((x-208)/6)*ease((253-x)/7)*ease((8-abs(y-curve))/5) *
            ease((y-339)/5)*ease((365-y)/5))


def key_delta(cel,x0,y0,before,art):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    sy,sx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    u,v = (sx-20)/SCALE-x0,sy/SCALE-y0
    a = cel[...,3:]
    initial = cel[...,:3]*a
    initial_frame = remap(initial,u,v)
    corrected = initial.copy()
    donor = remap(art,x,y)
    observed = remap(before,x,y)
    material = np.minimum(lavender(observed),lavender(donor))
    continuous = cv2.erode((material>.20).astype(np.float32),np.ones((3,3),np.uint8))
    support = (shade_band(x,y)*ease((a[...,0]-.985)/.014) *
               ease(material/.58)*continuous)
    for _ in range(5):
        predicted = before+remap(corrected,u,v)-initial_frame
        err = remap(np.clip(art-predicted,-.20,.20),x,y)
        corrected = np.clip(corrected+err*(support*.58)[...,None],0,a)
    return (corrected-initial)/np.maximum(a,1e-6)


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for name in [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
                 *(f"{kind}{i}.png" for kind in ("ThinkSkin","ThinkBrowExtension") for i in indices)]:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v96","tracking-v97")
                    .replace("追従 v96","追従 v97"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    peak = poses[POSE]
    name,x0,y0 = peak[:3]
    cel = read_rgba(base/(name+".png"))
    with Image.open(work/ART) as image:
        art = np.asarray(image.convert("RGB"),dtype=np.float32)/255
    raw = np.memmap(base/"v96-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    before = raw[HOLD+FRAME].astype(np.float32)/255
    delta = key_delta(cel,int(x0),int(y0),before,art)
    cel[...,:3] += delta
    save_rgba(work/(name+".png"),cel)

    # Carry only low-frequency shading to either side of the key.
    soft = cv2.GaussianBlur(delta,(0,0),1.6)
    center,direction = hand_coordinates(read_sprite(base,peak))
    for offset in (-2,-1,1,2):
        row = poses[POSE+offset]
        name,x,y = row[:3]
        cel = read_rgba(base/(name+".png"))
        current_center,current_direction = hand_coordinates(read_sprite(base,row))
        cos = np.dot(direction,current_direction)
        sin = direction[0]*current_direction[1]-direction[1]*current_direction[0]
        yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
        u = (xx+int(x))*SCALE+20-current_center[0]
        v = (yy+int(y))*SCALE-current_center[1]
        src_x = (u*cos+v*sin+center[0]-20)/SCALE-int(x0)
        src_y = (-u*sin+v*cos+center[1])/SCALE-int(y0)
        strength = .22 if abs(offset)==1 else .07
        inside = (strength*lavender(cel[...,:3])*ease((cel[...,3]-.985)/.014))[...,None]
        cel[...,:3] += remap(soft,src_x,src_y)*inside
        save_rgba(work/(name+".png"),cel)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
