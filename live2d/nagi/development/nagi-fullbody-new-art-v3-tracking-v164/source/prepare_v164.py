"""Blend the Explain sleeve and rear-hair occlusion into the next exposure."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v163/source"))
from prepare_v163 import SCALE, copy_inputs, ease, extract, load_cel, premultiply, sample, write_json

# The next exposure is the continuity guide. Use its silhouette only around
# the contact area, and ease into it a frame earlier where the sleeve overlaps.
GUIDE = 24
EDITS = {22:(.43,0.,2.), 23:(.91,0.,0.)}
BOX = (171,304,278,435)


def edit_cel(original,guide,left,top,amount,dx,dy):
    v,u = np.indices(original.shape[:2],dtype=np.float32)
    x,y = (u+left)*SCALE+20,(v+top)*SCALE
    original_pm = premultiply(original)
    guide_pm = sample(guide,u-dx/SCALE,v-dy/SCALE)

    # Stay outside the cuff above the overlap. The lower part can reach the
    # exposed old hair tips, where the original strands otherwise flicker.
    left_bound = np.interp(y[:,0],[310,339,354,366,375,392,429],
                          [242,227,215,204,181,177,215])[:,None]
    right_bound = np.interp(y[:,0],[310,351,380,410,429],
                           [273,274,269,261,252])[:,None]
    region = ease((x-left_bound)/13)*ease((right_bound-x)/13)
    region *= ease((y-320)/26)*ease((432-y)/15)

    # Keep even the antialiased skin and the wrist-cuff contact line.
    r,g,b = np.moveaxis(original[...,:3].astype(np.int16),-1,0)
    skin = np.uint8((r>120)&(r-g>12)&(g-b>1)&(original[...,3]>0))
    clear_of_hand = 1-cv2.dilate(skin,np.ones((13,13),np.uint8))
    if np.any(skin):
        distance = cv2.distanceTransform(clear_of_hand,cv2.DIST_L2,5)*SCALE
        region *= ease(distance/4)

    weight = region*amount
    mixed = original_pm+(guide_pm-original_pm)*weight[...,None]
    alpha = mixed[...,3]
    rgb = mixed[...,:3]/np.maximum(alpha[...,None],1e-5)
    # Keep one dominant hair boundary in the transition instead of painting
    # both sets of tips as translucent strands.
    threshold = np.clip((alpha-.20)/.60,0,1)
    silhouette = ease((weight-.24)/.54)
    alpha = alpha+(threshold-alpha)*silhouette*.9

    patch = np.uint8(np.rint(np.clip(np.dstack((rgb,alpha)),0,1)*255))
    return np.where((weight>0)[...,None],patch,original)


def main(base,work,output):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        rows = {row[0]:row for row in csv.reader(stream)}

    x0,y0,x1,y1 = BOX
    left,top = int((x0-20)/SCALE),int(y0/SCALE)
    right,bottom = int(np.ceil((x1-20)/SCALE)),int(np.ceil(y1/SCALE))
    *_,guide_image,guide_box = extract(base,rows,GUIDE,left,top,right,bottom)
    guide = premultiply(np.asarray(guide_image.crop(guide_box)))
    changes = []
    for frame,(weight,dx,dy) in EDITS.items():
        name = f"ExplainJoined47_{frame+68:03}"
        row = rows[name]
        origin_x,origin_y = map(int,row[1:3])
        image = load_cel(base,row)
        box = (left-origin_x,top-origin_y,right-origin_x,bottom-origin_y)
        if box[0]<0 or box[1]<0 or box[2]>image.width or box[3]>image.height:
            raise ValueError(f"Retouch extends beyond {name}")
        original = np.asarray(image.crop(box))
        result = edit_cel(original,guide,left,top,weight,dx,dy)
        difference = np.any(original!=result,axis=2)
        assert difference.any(),frame
        image.paste(Image.fromarray(result),box[:2])
        image.save(work/f"{name}.png",optimize=True)
        changes.append({"frame":frame,"mesh":name,"guide_offset_xy":[dx,dy],
                        "weight":weight,"changed_texels":int(difference.sum())})

    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v163","tracking-v164")
                    .replace("追従 v163","追従 v164"),encoding="utf-8")
    preview = output/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"retouch_window":BOX,"guide_frame":GUIDE,"frames":changes})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
