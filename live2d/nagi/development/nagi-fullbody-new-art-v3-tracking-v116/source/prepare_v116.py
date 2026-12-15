"""Fit the negative-yaw head contours to the registered intermediate artwork."""
import argparse
import csv
import json
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v115/source"))
from prepare_v115 import adjust_sprite, ease, rgb, write_json

# Screen-space coordinates in the common 640x960 render.
REGIONS = {
    "outer_hair": (235,91,265,156),
    "fringe_tip": (273,126,305,156),
    "temple_strand": (315,131,343,173),
    "ear": (335,124,365,164),
    "cheek_jaw": (269,157,329,192),
}
# Frame, reference angle, and hand-checked support for each landmark.
# The regions are translated with the yaw so they continue to surround the
# same features as the head returns. Masked optimization below finds the shift.
KEYS = ((406,-4.41,17),(432,-9.18,8),(415,-11.77,4),(423,-14.57,0))
SCALE = .9375
BOX = (218,52,424,213)


def window(box):
    l,t,r,b=box
    xx,yy=np.meshgrid(np.arange(640,dtype=np.float32),np.arange(960,dtype=np.float32))
    fx=np.clip((xx-l+10)/16,0,1)*np.clip((r+10-xx)/16,0,1)
    fy=np.clip((yy-t+10)/16,0,1)*np.clip((b+10-yy)/16,0,1)
    return (fx*fy)**2*(3-2*fx*fy)


def scores(a,b,box,max_shift=5):
    """Measure robust directional contour correspondence without resampling the reference."""
    l,t,r,bottom=box
    a_gray,b_gray=[cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY),(3,3),.7).astype(np.float32) for x in (a,b)]
    def edges(gray):
        return np.dstack((cv2.Sobel(gray,cv2.CV_32F,1,0),cv2.Sobel(gray,cv2.CV_32F,0,1)))
    src,target=edges(a_gray),edges(b_gray)[t:bottom,l:r]
    weight=np.minimum(np.linalg.norm(target,axis=2)/68,1)*.8+.2
    def loss(dx,dy):
        patch=src[t-dy:bottom-dy,l-dx:r-dx]
        delta=np.linalg.norm(patch-target,axis=2)
        return float(np.sum(np.minimum(delta,160)*weight)/(weight.sum())+.38*(dx*dx+dy*dy))
    trial=[(loss(dx,dy),dx,dy) for dy in range(-max_shift,max_shift+1) for dx in range(-max_shift,max_shift+1)]
    value,dx,dy=min(trial)
    initial=loss(0,0)
    return (dx,dy),initial,value


def shifted(box, x):
    l,t,r,b=box
    return (l+x,t,r+x,b)


def correction(a,b,shift):
    sum_w=np.zeros(a.shape[:2],np.float32)
    dims=np.zeros(a.shape[:2]+(2,),np.float32)
    report={}
    for name,base_box in REGIONS.items():
        box=shifted(base_box,shift)
        (dx,dy),initial,fit=scores(a,b,box)
        # Small corrections work best when the source and model depict
        # different highlights. The push is weighted by matching confidence.
        weight=window(box)*np.clip((initial-fit)/9,0,.88)
        dims[...,0] -= dx*weight
        dims[...,1] -= dy*weight
        sum_w += weight
        report[name]={"box":box,"target_shift_px":[dx,dy],"original_contour_cost":round(initial,3),"best_contour_cost":round(fit,3)}
    flow=dims/np.maximum(sum_w[...,None],1)
    return cv2.GaussianBlur(flow,(0,0),2.2),report


def interpolate(angle, keys):
    if angle <= keys[0][0] or angle >= keys[-1][0]:
        return np.zeros_like(keys[0][1])
    for (l,lo),(r,hi) in zip(keys,keys[1:]):
        if l<=angle<=r:
            w=ease((angle-l)/(r-l))
            return lo*(1-w)+hi*w
    raise ValueError(angle)


def main(base,prior,work,out):
    cv2.setNumThreads(3)
    work.mkdir(parents=True,exist_ok=True)
    (out/"preview").mkdir(parents=True,exist_ok=True)
    for path in base.iterdir():
        if path.is_file() and path.suffix in (".png",".csv",".java") and not path.name.startswith("texture_"):
            copyfile(path,work/path.name)
    source=np.memmap(base/"compare/continuity-v115.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    fields={}
    record={}
    for frame,angle,offset in KEYS:
        art=rgb(prior/"art-fit/registered"/f"f{frame:03}.png")
        flow,measured=correction(source[frame],art,offset)
        fields[angle]=flow
        record[frame]={"yaw":angle,"regions":measured}
    fields[-16]=fields[-14.57]*.66
    fields[-22]=np.zeros_like(flow)
    fields[-2]=np.zeros_like(flow)
    ordered=sorted(fields.items())
    shade=np.zeros(source.shape[1:],np.float32)
    cels=0
    for suffix,angle in csv.reader((base/"turn-plates.csv").read_text().splitlines()):
        angle=float(angle)
        if not -16<=angle<-2:
            continue
        flow=interpolate(angle,ordered)
        for layer in ("TurnHead","TurnFringe"):
            adjust_sprite(work/f"{layer}{suffix}.png",(207-20)/SCALE,39/SCALE,flow,shade,1,False)
            cels+=1
    # Shift rims and iris together by changing the placement key, preserving
    # aperture, iris size and each eye's existing independent input. The jaw
    # and hair remain on their respective texture planes.
    path=work/"turn-features.csv"
    with path.open(newline="",encoding="utf-8") as file:
        rows=[list(map(float,row)) for row in csv.reader(file)]
    eyes={-16:(-.6,.5,-.2,.8),-12:(-.25,.35,-.25,.55),-8:(0,.15,0,.3)}
    for row in rows:
        for i,value in enumerate(eyes.get(row[0],()),1):
            row[i]+=value/SCALE
    with path.open("w",newline="",encoding="utf-8") as file:
        csv.writer(file,lineterminator="\n").writerows(rows)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v115","tracking-v116").replace("追従 v115","追従 v116"),encoding="utf-8")
    write_json(out/"preview/part-fit.json",{"reference_frames":record,"changed_cels":cels,"eye_placement_px_at_yaw":eyes,
                                           "yaw_taper_starts_at":-2,"pose_keys_unchanged":True})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","prior","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
