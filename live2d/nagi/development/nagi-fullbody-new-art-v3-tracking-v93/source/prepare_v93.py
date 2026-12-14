"""Register the cuff stitching and sleeve shading to the 1.77 second wave drawing."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("93")+"92")
sys.path.insert(0,str(OLD/"source"))
from prepare_v92 import (ART, BACKGROUND, FRAME, HEIGHT, HOLD, POSE, SCALE, WIDTH,
                         ease, hand_coordinates, inputs, lavender, read_rgba,
                         read_sprite, remap, save_rgba, window)

SEAM_X = (195,197,199,201,203,205,207,209,211,213,215,217,219,221,223)
SEAM_Y = (311,314,316,317,317,317,316,315,314,313,311,309,306,302,299)
SHADOWS = ((198,315,224,333), (218,317,244,350), (210,343,246,363))


def seam_band(x,y):
    center = np.interp(x,SEAM_X,SEAM_Y)
    return (ease((x-194)/5)*ease((224-x)/5) *
            ease((5-abs(y-center))/3))


def shade_band(x,y):
    areas = [window(x,y,*box,5) for box in SHADOWS]
    return np.maximum.reduce(areas)


def cuff_delta(cel,x0,y0,before,art):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    sy,sx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    px,py = (sx-20)/SCALE-x0,sy/SCALE-y0
    a = cel[...,3:]
    original = cel[...,:3]*a
    screen_alpha = remap(a[...,0],px,py)[...,None]
    background = BACKGROUND*(1-screen_alpha)
    predicted_before = remap(original,px,py)+background

    observed = remap(before,x,y)
    source_art = remap(art,x,y)
    inside = ease((a[...,0]-.96)/.037)
    inside *= cv2.erode((inside>.01).astype(np.float32),np.ones((3,3),np.uint8))
    # Unlike a fabric shadow, the thread line can be dark. Use nearby fabric
    # evidence for the seam, but always protect the cuff's outer edge and skin.
    rgb_support = cv2.GaussianBlur(lavender(observed)*lavender(source_art),(0,0),1.15)
    seam = seam_band(x,y)*inside*ease(rgb_support/.25)
    shade = shade_band(x,y)*inside*lavender(source_art)*lavender(observed)
    seam *= ease((y-300)/6)

    adjusted = original.copy()
    for _ in range(5):
        predicted = before+remap(adjusted,px,py)+background-predicted_before
        delta = art-predicted
        line = np.clip(remap(delta,x,y),-.22,.22)*(.49*seam)[...,None]
        shadow = np.clip(remap(cv2.GaussianBlur(delta,(0,0),.72),x,y),-.10,.10)*(.33*shade)[...,None]
        adjusted = np.clip(adjusted+line+shadow,0,a)
    delta = (adjusted-original)/np.maximum(a,1e-6)
    # Only the broad shadow is transported to the adjacent poses. The
    # original stitch line itself stays fixed on those frames.
    soft_delta = cv2.GaussianBlur(delta,(0,0),1.75)*shade[...,None]*(1-.78*seam[...,None])
    return delta,soft_delta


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v92","tracking-v93")
                    .replace("追従 v92","追従 v93"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    peak = poses[POSE]
    name,x0,y0 = peak[:3]
    cel = read_rgba(base/(name+".png"))
    with Image.open(work/ART) as image:
        art = np.asarray(image.convert("RGB"),dtype=np.float32)/255
    raw = np.memmap(base/"v92-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    before = raw[HOLD+FRAME].astype(np.float32)/255
    correction,soft = cuff_delta(cel,int(x0),int(y0),before,art)
    cel[...,:3] += correction
    save_rgba(work/(name+".png"),cel)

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
        weight = (.12 if abs(offset)==2 else .30)
        inside = (weight*lavender(cel[...,:3])*ease((cel[...,3]-.98)/.018))[...,None]
        cel[...,:3] += remap(soft,src_x,src_y)*inside
        save_rgba(work/(name+".png"),cel)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
