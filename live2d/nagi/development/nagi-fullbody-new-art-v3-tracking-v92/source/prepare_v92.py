"""Adjust the sleeve shadows while preserving the v91 finger pose."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("92")+"91")
sys.path.insert(0,str(OLD/"source"))
from prepare_v91 import (ART, BACKGROUND, FRAME, HEIGHT, HOLD, POSE, SCALE, WIDTH,
                         ease, inputs, lavender, remap, window)
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v88/source"))
from prepare_v88 import hand_coordinates, read_sprite

# Under the cuff, diagonal crease, and lower turn of the forearm.
FOLDS = (
    ("cuff_underfold", (196,311,226,331), 5),
    ("diagonal_crease", (222,316,245,345), 6),
    ("lower_sleeve", (212,342,246,364), 6),
)


def read_rgba(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGBA"),dtype=np.float32)/255


def save_rgba(path, pixels):
    Image.fromarray(np.rint(np.clip(pixels,0,1)*255).astype(np.uint8)).save(path,optimize=True)


def key_delta(cel,x0,y0,before,art):
    y,x = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    u,v = (x+x0)*SCALE+20,(y+y0)*SCALE
    sy,sx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    px,py = (sx-20)/SCALE-x0,sy/SCALE-y0
    alpha = cel[...,3:]
    raw = cel[...,:3]*alpha
    opacity = remap(alpha[...,0],px,py)[...,None]
    initial = remap(raw,px,py) + BACKGROUND*(1-opacity)
    areas = [window(u,v,*box,feather) for _,box,feather in FOLDS]
    cut = np.maximum.reduce(areas)
    cloth = np.minimum(lavender(remap(before,u,v)),lavender(remap(art,u,v)))
    # Suppress editing at the nearby hair, background, and antialiased sleeve edges.
    safe = cut*cloth*ease((alpha[...,0]-.97)/.029)
    safe *= cv2.erode((safe>0).astype(np.float32),np.ones((3,3),np.uint8))
    current = raw.copy()
    for _ in range(4):
        rendered = remap(current,px,py) + BACKGROUND*(1-opacity)
        signal = np.clip(art-(before+rendered-initial),-.085,.085)
        current = np.clip(current+remap(signal,u,v)*(safe*.46)[...,None],0,alpha)
    return (current-raw)/np.maximum(alpha,1e-6)


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices=[row[0] for row in csv.reader(stream)]
    assets=[*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
            *(f"{kind}{i}.png" for kind in ("ThinkSkin","ThinkBrowExtension") for i in indices)]
    for name in assets:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v91","tracking-v92")
                    .replace("追従 v91","追従 v92"),encoding="utf-8")

    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses={int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    peak=poses[POSE]
    name,x0,y0=peak[:3]
    cel=read_rgba(base/(name+".png"))
    with Image.open(work/ART) as image:
        art=np.asarray(image.convert("RGB"),dtype=np.float32)/255
    raw=np.memmap(base/"v91-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    before=raw[HOLD+FRAME].astype(np.float32)/255
    correction=key_delta(cel,int(x0),int(y0),before,art)
    cel[...,:3] += correction
    save_rgba(work/(name+".png"),cel)

    center,direction=hand_coordinates(read_sprite(base,peak))
    # Cloth color only is eased around the key, with no silhouette blending.
    for offset in (-2,-1,1,2):
        row=poses[POSE+offset]
        sprite,x,y=row[:3]
        cel=read_rgba(base/(sprite+".png"))
        other_center,other_direction=hand_coordinates(read_sprite(base,row))
        cos=np.dot(direction,other_direction)
        sin=direction[0]*other_direction[1]-direction[1]*other_direction[0]
        yy,xx=np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
        u=(xx+int(x))*SCALE+20-other_center[0]
        v=(yy+int(y))*SCALE-other_center[1]
        sample_x=(u*cos+v*sin+center[0]-20)/SCALE-int(x0)
        sample_y=(-u*sin+v*cos+center[1])/SCALE-int(y0)
        amount=.07 if abs(offset)==2 else .22
        inside=(amount*lavender(cel[...,:3])*ease((cel[...,3]-.98)/.018))[...,None]
        cel[...,:3] += remap(correction,sample_x,sample_y)*inside
        save_rgba(work/(sprite+".png"),cel)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
