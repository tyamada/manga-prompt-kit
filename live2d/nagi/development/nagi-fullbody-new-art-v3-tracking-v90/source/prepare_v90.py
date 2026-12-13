"""Refine the visible finger gaps and sleeve creases at the wave key."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("90") + "89")
sys.path.insert(0, str(OLD.with_name(OLD.name.removesuffix("89") + "88")/"source"))
from prepare_v88 import (ART, HEIGHT, HOLD, SCALE, WIDTH,
                         ease, hand_coordinates, inputs, lavender, read_sprite, remap)

PEAK = 49
FRAME = 53
BACKGROUND = np.array((244,245,248), dtype=np.float32)/255
GAPS = ((183,239,211,278), (137,237,177,288))
INNER_EDGE = ((150,250,188,276),)
FOLDS = ((196,306,247,357),)


def window(yy, xx, boxes, feather):
    weight = np.zeros_like(xx)
    for x0,y0,x1,y1 in boxes:
        local = (ease((xx-x0)/feather)*ease((x1-xx)/feather) *
                 ease((yy-y0)/feather)*ease((y1-yy)/feather))
        weight = np.maximum(weight,local)
    return weight


def skin(rgb):
    r,g,b = np.moveaxis(rgb*255,-1,0)
    return (r>150)&(r-g>14)&(r-b>24)


def improve_key(image, x0, y0, art, displayed):
    rgba = np.asarray(image.convert("RGBA"),dtype=np.float32)/255
    h,w = rgba.shape[:2]
    yy,xx = np.mgrid[:h,:w].astype(np.float32)
    sx,sy = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    gy,gx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    u,v = (gx-20)/SCALE-x0,gy/SCALE-y0
    original = np.dstack((rgba[...,:3]*rgba[...,3:],rgba[...,3]))

    corrected = original.copy()
    reference = remap(original,u,v)
    baseline = reference[...,:3]+BACKGROUND*(1-reference[...,3:])
    hand = np.maximum(window(sy,sx,GAPS,4.),window(sy,sx,INNER_EDGE,5.)*.70)
    cloth = window(sy,sx,FOLDS,7.)*ease((rgba[...,3]-.95)/.045)
    skin_ref = skin(art)
    # Recover the color of the antialiased skin side of the outline.
    # Opacity and all wrist coordinates remain fixed.
    for _ in range(6):
        current = remap(corrected,u,v)
        composite = np.clip(displayed+current[...,:3]+BACKGROUND*(1-current[...,3:])-baseline,0,1)
        current_skin = skin(composite)
        fringing = skin_ref.astype(np.float32)-current_skin.astype(np.float32)
        softened = cv2.GaussianBlur(fringing,(0,0),.45)
        target = art.copy()
        target[...,0] += .025*softened
        target[...,2] -= .0095*softened
        residual = remap(target-composite,sx,sy)*(hand*.28+cloth*.32)[...,None]
        skin_color = remap(fringing,sx,sy)*hand*.22
        residual[...,0] += skin_color
        residual[...,2] -= skin_color*.22
        corrected[...,:3] = np.clip(corrected[...,:3]+residual,0,corrected[...,3:])
    alpha = corrected[...,3:]
    rgb = corrected[...,:3]/np.maximum(alpha,1e-7)
    result = np.concatenate((rgb,alpha),axis=2)
    return np.where(((hand+cloth)>0)[...,None],result,rgba)


def prepare(base, work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [r[0] for r in csv.reader(stream)]
    assets = [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
              *(f"{part}{i}.png" for part in ("ThinkSkin","ThinkBrowExtension") for i in indices)]
    for name in assets:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v89","tracking-v90")
                    .replace("追従 v89","追従 v90"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    by_pose = {int(row[4]):row for row in rows if row[0].startswith("WaveJoined19_")}
    peak = by_pose[PEAK]
    art = np.asarray(Image.open(work/ART).convert("RGB"),dtype=np.float32)/255
    raw = np.memmap(base/"v89-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    displayed = raw[HOLD+FRAME].astype(np.float32)/255
    with Image.open(base/(peak[0]+".png")) as image:
        peak_before = np.asarray(image.convert("RGBA"),dtype=np.float32)/255
        updated = improve_key(image,int(peak[1]),int(peak[2]),art,displayed)
    Image.fromarray(np.rint(np.clip(updated,0,1)*255).astype(np.uint8)).save(work/(peak[0]+".png"),optimize=True)

    # Transfer only the small fabric color correction to neighboring poses.
    # The existing single outline of each nearby hand is retained.
    ref_center,ref_direction = hand_coordinates(read_sprite(base,peak))
    delta = updated[...,:3]-peak_before[...,:3]
    yy,xx = np.mgrid[:delta.shape[0],:delta.shape[1]].astype(np.float32)
    delta *= window((yy+int(peak[2]))*SCALE,(xx+int(peak[1]))*SCALE+20,FOLDS,6.)[...,None]
    for pose in (PEAK-2,PEAK-1,PEAK+1,PEAK+2):
        row = by_pose[pose]
        name,x0,y0 = row[:3]
        center,direction = hand_coordinates(read_sprite(base,row))
        cos = np.dot(ref_direction,direction)
        sin = ref_direction[0]*direction[1]-ref_direction[1]*direction[0]
        with Image.open(base/(name+".png")) as image:
            cel = np.asarray(image.convert("RGBA"),dtype=np.float32)/255
        yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
        sx = (xx+int(x0))*SCALE+20-center[0]
        sy = (yy+int(y0))*SCALE-center[1]
        u = (sx*cos+sy*sin+ref_center[0]-20)/SCALE-int(peak[1])
        v = (-sx*sin+sy*cos+ref_center[1])/SCALE-int(peak[2])
        weight = (.48 if abs(pose-PEAK)==1 else .16)
        cel[...,:3] += remap(delta,u,v)*(weight*lavender(cel[...,:3])*ease((cel[...,3]-.95)/.04))[...,None]
        Image.fromarray(np.rint(np.clip(cel,0,1)*255).astype(np.uint8)).save(work/(name+".png"),optimize=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
