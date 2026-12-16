"""Refine the Explain wrist and cuff trajectory without moving the F025 hand."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v162/source"))
from prepare_v162 import SCALE, copy_inputs, ease, load_cel, premultiply, sample, write_json

# Offsets apply to the hand and cuff together. Wrist centers and angles are
# estimated from the fixed view. The elbow tapers the effect into the sleeve.
# frame: dx, dy, degrees about the wrist, wrist_x, wrist_y
KEYS = {
    18:(0,0,0,202,401), 20:(-5,2,0,194,365),
    22:(-10,3,0,210,346), 23:(-11,4,2,211,339),
    24:(-4.5,2,0,208,339), 25:(0,0,0,208,339), 27:(0,0,0,210,339),
    29:(-3,-2,4,210,338), 31:(-10,-5,8,209,340),
    32:(-15,-8,10,205,339), 33:(-13,-7,8,208,340),
    35:(-5,-3,3,211,347), 36:(0,0,0,212,349),
}
WINDOW = (105,272,282,449)


def coordinates(frame):
    if frame in KEYS:
        return np.float32(KEYS[frame])
    a,b = next((a,b) for a,b in zip(KEYS,tuple(KEYS)[1:]) if a < frame < b)
    t = (frame-a)/(b-a)
    # Use a gradual translation, without stopping at the in-between keys.
    return (1-t)*np.float32(KEYS[a])+t*np.float32(KEYS[b])


def extract(work, rows, frame, left, top, right, bottom):
    pose = frame+68
    name = f"ExplainJoined47_{pose:03}"
    row = rows[name]
    old_left, old_top = map(int,row[1:3])
    image = load_cel(work,row)
    extension = f"ExplainFingerExtension157_{pose:03}"
    merged_left = min(left,old_left)
    merged = Image.new("RGBA",(image.width+old_left-merged_left,image.height))
    if extension in rows:
        ext = rows[extension]
        merged.alpha_composite(load_cel(work,ext),(int(ext[1])-merged_left,int(ext[2])-old_top))
    merged.alpha_composite(image,(old_left-merged_left,0))
    box = (left-merged_left,top-old_top,right-merged_left,bottom-old_top)
    return row, extension, image.width, merged_left,merged,box


def transform(source,u,v,x,y,pose):
    dx,dy,angle,wx,wy = pose
    rx = x-wx-dx
    ry = y-wy-dy
    angle = np.deg2rad(angle)
    local_x = wx+np.cos(angle)*rx+np.sin(angle)*ry-x
    local_y = wy-np.sin(angle)*rx+np.cos(angle)*ry-y
    # Exterior of the hand gets the same transform as the cuff. The upper arm
    # and the free ends of the hair stay anchored to the existing pose.
    sleeve = ease((wx+49-x)/26)*ease((wy+44-y)/18)*ease((y-wy+65)/22)
    heel = ease((y-wy+74)/18)*ease((wy+58-y)/13)
    hand = ease((wx+13-x)/18)*heel
    effect = np.maximum(sleeve,hand)*ease((x-WINDOW[0])/10)*ease((WINDOW[2]-x)/12)
    hair_below_cuff = ease((x-wx+29)/55)*ease((y-wy-6)/32)
    effect *= (1-hair_below_cuff)*ease((y-WINDOW[1])/12)*ease((WINDOW[3]-y)/13)
    tu,tv = u+local_x*effect/SCALE,v+local_y*effect/SCALE
    shifted = sample(source,tu,tv)
    # The transfer owns skin and blouse pixels. Restore the existing hair
    # wherever neither the old nor the new sleeve occupies the same area.
    alpha = source[...,3]
    red = source[...,0]/np.maximum(alpha,1e-5)
    arm = np.uint8((red>.48)&(alpha>.43))
    arm = cv2.morphologyEx(arm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    arm = cv2.dilate(arm,np.ones((5,5),np.uint8)).astype(np.float32)
    overlap = np.maximum(arm,sample(arm,tu,tv))
    coverage = cv2.GaussianBlur(overlap,(0,0),1.15)
    return source+(shifted-source)*coverage[...,None]


def main(base,work,output):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        rows = {row[0]:row for row in csv.reader(stream)}

    x0,y0,x1,y1 = WINDOW
    left = int((x0-20)/SCALE)
    top = int(y0/SCALE)
    right = int(np.ceil((x1-20)/SCALE))
    bottom = int(np.ceil(y1/SCALE))
    v,u = np.indices((bottom-top,right-left),dtype=np.float32)
    x,y = (u+left)*SCALE+20,(v+top)*SCALE
    *_,held_image,held_box = extract(base,rows,25,left,top,right,bottom)
    held = premultiply(np.asarray(held_image.crop(held_box)))
    edits = []
    for frame in range(19,36):
        if 25 <= frame <= 27:
            continue
        pose = coordinates(frame)
        row,ext_name,width,merged_left,merged,box = extract(base,rows,frame,left,top,right,bottom)
        original = premultiply(np.asarray(merged.crop(box)))
        result = transform(original,u,v,x,y,pose)
        if frame == 24:
            # Draw the fingers once using the next pose's clean silhouette.
            # The fade meets the middle of the sleeve, beyond the cuff contour.
            shift = ease((232-x)/23)*ease((384-y)/19)
            bridge = sample(held,u-pose[0]*shift/SCALE,v-pose[1]*shift/SCALE)
            amount = ease((278-x)/36)*ease((y-253)/35)*ease((424-y)/33)
            result = original+(bridge-original)*amount[...,None]

        alpha = result[...,3:4]
        rgb = result[...,:3]/np.maximum(alpha,1e-5)
        patch = np.uint8(np.rint(np.clip(np.concatenate((rgb,alpha),axis=-1),0,1)*255))
        merged.paste(Image.fromarray(patch),box[:2])
        old_left,old_top = map(int,row[1:3])
        offset = old_left-merged_left
        artwork = merged.crop((offset,0,offset+width,merged.height))
        artwork.save(work/f"{row[0]}.png",optimize=True)
        extension = merged.crop((0,0,offset,merged.height))
        extent = extension.getbbox()
        if extent and extent[2] == offset:
            overlap = np.array(merged.crop((0,0,offset+2,merged.height)))
            overlap[:,offset:,3] = np.rint(overlap[:,offset:,3]*[.80,.30]).astype(np.uint8)
            extension = Image.fromarray(overlap)
            extent = extension.getbbox()
        if extent:
            extension.crop(extent).save(work/f"{ext_name}.png",optimize=True)
            rows[ext_name] = [ext_name,str(merged_left+extent[0]),str(old_top+extent[1]),"99",row[4]]
        else:
            rows.pop(ext_name,None)
        edits.append({"frame":frame,"offset_xy":pose[:2].tolist(),
                      "rotation_degrees":float(pose[2]),"bridge_from_25":frame==24})

    with (work/"sprites.csv").open("w",encoding="ascii",newline="") as stream:
        csv.writer(stream).writerows(rows.values())
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v162","tracking-v163")
                    .replace("追従 v162","追従 v163"),encoding="utf-8")
    preview = output/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"window":WINDOW,"frames":edits,"frame_25": "unchanged"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
