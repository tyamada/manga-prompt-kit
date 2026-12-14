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
OLD = ROOT.with_name(ROOT.name.removesuffix("89") + "88")
sys.path.insert(0, str(OLD/"source"))
from prepare_v88 import (ART, HEIGHT, HOLD, SCALE, WIDTH, authored_fingers,
                         ease, hand_coordinates, inputs, lavender, read_sprite, remap)

PEAK = 49
FRAME = 53
BACKGROUND = np.array((244,245,248), dtype=np.float32)/255
GAPS = ((147,247,185,267), (141,259,178,278), (151,275,172,286), (185,245,206,274))
FOLDS = ((200,305,230,327), (212,320,245,354))


def window(yy, xx, boxes, feather):
    weight = np.zeros_like(xx)
    for x0,y0,x1,y1 in boxes:
        local = (ease((xx-x0)/feather)*ease((x1-xx)/feather) *
                 ease((yy-y0)/feather)*ease((y1-yy)/feather))
        weight = np.maximum(weight,local)
    return weight


def improve_key(image, x0, y0, art, donor, displayed):
    rgba = np.asarray(image.convert("RGBA"),dtype=np.float32)/255
    h,w = rgba.shape[:2]
    yy,xx = np.mgrid[:h,:w].astype(np.float32)
    sx,sy = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    gy,gx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    u,v = (gx-20)/SCALE-x0,gy/SCALE-y0
    original = np.dstack((rgba[...,:3]*rgba[...,3:],rgba[...,3]))
    calculated = remap(original,u,v)
    # Calibrate the correction against the actual Core render. This retains
    # the existing antialiased contour outside the gaps and the thumb edge.
    calibration = displayed - (calculated[...,:3]+BACKGROUND*(1-calculated[...,3:]))
    hand_weight = window(sy,sx,GAPS,5.)
    cloth = window(sy,sx,FOLDS,7.)
    cloth *= ease((rgba[...,3]-.94)/.055)*lavender(rgba[...,:3])*lavender(remap(art,sx,sy))
    matte = donor[...,3]
    alpha_weight = hand_weight*ease(remap(np.max(abs(art-BACKGROUND),axis=2),sx,sy)/.04)
    edge = cv2.GaussianBlur(rgba[...,3],(0,0),.8)
    alpha_weight = np.maximum(alpha_weight,hand_weight*ease(edge/.14))
    corrected = original.copy()
    for _ in range(3):
        current = remap(corrected,u,v)
        composite = current[...,:3]+BACKGROUND*(1-current[...,3:])+calibration
        alpha_delta = remap(matte-current[...,3],sx,sy)*alpha_weight*.67
        alpha_delta = np.clip(alpha_delta,-corrected[...,3],1-corrected[...,3])
        residual = remap(art-composite,sx,sy)
        rgb_delta = (residual*(hand_weight*.60+cloth*.45)[...,None]
                     + alpha_delta[...,None]*BACKGROUND)
        corrected[...,3] += alpha_delta
        corrected[...,:3] = np.clip(corrected[...,:3]+rgb_delta,0,corrected[...,3:])
    alpha = corrected[...,3:]
    rgb = corrected[...,:3]/np.maximum(alpha,1e-7)
    result = np.concatenate((rgb,alpha),axis=2)
    result = np.where(((hand_weight+cloth)>0)[...,None],result,rgba)
    return result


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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v88","tracking-v89")
                    .replace("追従 v88","追従 v89"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    by_pose = {int(row[4]):row for row in rows if row[0].startswith("WaveJoined19_")}
    peak = by_pose[PEAK]
    art = np.asarray(Image.open(work/ART).convert("RGB"),dtype=np.float32)/255
    donor = authored_fingers(art)
    raw = np.memmap(base/"v88-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    displayed = raw[HOLD+FRAME].astype(np.float32)/255
    with Image.open(base/(peak[0]+".png")) as image:
        peak_before = np.asarray(image.convert("RGBA"),dtype=np.float32)/255
        updated = improve_key(image,int(peak[1]),int(peak[2]),art,donor,displayed)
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
