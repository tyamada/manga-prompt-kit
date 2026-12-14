"""Restore the original forearm fabric through the two sleeve transitions."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage

# The neighboring frames are included so repair strength can taper into
# the original v2 playback on either side of each requested interval.
TRANSITIONS = (
    (4,13,range(5,13),"idle","bow-01"),
    (58,71,range(66,71),"bow-04","idle"),
)
SIDES = ("R","L")


def smooth(t):
    u = np.clip(t,0,1)
    return u*u*(3-2*u)


def mix(a,b,t):
    return a+(b-a)*t


def load_reference(root,art_dir,name,crop,rigs):
    with Image.open(art_dir/(name+".png")) as im:
        original = np.asarray(im.convert("RGBA").crop(crop))
    x0,y0,x1,y1 = crop
    masks = {side:Image.new("L",(x1-x0,y1-y0)) for side in SIDES}
    for layer in PSDImage.open(root/"psd"/(name+".psd")):
        for side in SIDES:
            if layer.name in ("UpperSleeve_"+side,"ForeSleeve_"+side):
                alpha = layer.topil().convert("RGBA").getchannel("A")
                masks[side].paste(255,(layer.left-x0,layer.top-y0,
                                       layer.right-x0,layer.bottom-y0),alpha)
    return original, {side:np.asarray(im)>100 for side,im in masks.items()}, rigs[name]["arm_pivots_px"]


def cloth(art):
    rgb=art[:,:,:3].astype(np.int16)
    return (rgb[:,:,0]>116)&(rgb[:,:,2]>=rgb[:,:,0]-5)&(art[:,:,3]>95)


def edges(mask,centers,xs):
    """Get a continuous left and right edge from the fabric near each pivot."""
    left,right = [],[]
    for row,center in enumerate(centers):
        pixels = np.flatnonzero(mask[row] & (np.abs(xs-center)<26))
        if len(pixels)<6:
            left.append(center-12)
            right.append(center+12)
            continue
        runs = np.split(pixels,np.where(np.diff(pixels)>2)[0]+1)
        run = min(runs,key=lambda r:(abs(xs[r].mean()-center)-.32*len(r)))
        xlo,xhi = xs[run[0]],xs[run[-1]]
        left.append(xlo)
        right.append(xhi)
    return [cv2.GaussianBlur(np.asarray(edge,dtype=np.float32)[:,None],(1,7),0)[:,0]
            for edge in (left,right)]


def centerline(joints,rows):
    a,b = (np.asarray(joints[key]) for key in ("elbow","wrist"))
    slope = (b[0]-a[0])/(b[1]-a[1])
    return a[0]+slope*(rows-a[1])


def normalized_forearm(joints,rows):
    return (rows-joints["elbow"][1])/(joints["wrist"][1]-joints["elbow"][1])


def register(source, side, target_joints, rows, cols, cross):
    art,masks,joints = source
    joints = joints[side]
    y0,x0 = rows[0],cols[0]
    belly = normalized_forearm(target_joints,rows)
    at_y = joints["elbow"][1]+belly*(joints["wrist"][1]-joints["elbow"][1])
    lo,hi = edges(masks[side]&cloth(art),centerline(joints,rows),cols)
    at_l = np.interp(at_y,rows,lo)
    at_r = np.interp(at_y,rows,hi)
    at_x = mix(at_l[:,None]+1,at_r[:,None]-1,np.clip(cross,0,1))
    return cv2.remap(art[:,:,:3],(at_x-x0).astype(np.float32),
                     np.broadcast_to((at_y-y0)[:,None],at_x.shape).astype(np.float32),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def restore(art,a,b,t,crop):
    x0,y0,x1,y1 = crop
    rows,cols = np.arange(y0,y1),np.arange(x0,x1)
    cloth_mask=cloth(art)
    corrected=art.copy()
    for side in SIDES:
        pivots = {key:mix(np.asarray(a[2][side][key]),np.asarray(b[2][side][key]),t)
                  for key in ("elbow","wrist")}
        center = centerline(pivots,rows)
        lo,hi = edges(cloth_mask,center,cols)
        cross = (cols[None,:]-lo[:,None])/np.maximum((hi-lo)[:,None],1)
        donor_a = register(a,side,pivots,rows,cols,cross)
        donor_b = register(b,side,pivots,rows,cols,cross)
        moving_tone = mix(donor_a.astype(np.float32),donor_b.astype(np.float32),t)
        valid = ((moving_tone[:,:,0]>124)&(moving_tone[:,:,2]>=moving_tone[:,:,0]-5))
        skin_edge = min(a[2][side]["wrist"][1],b[2][side]["wrist"][1])-23
        vertical = smooth((rows-414)/15)*smooth((min(481,skin_edge)-rows)/8)
        width = (hi-lo)[:,None]
        distance = np.minimum(cross,1-cross)*width
        inside = (cols[None,:]>lo[:,None])&(cols[None,:]<hi[:,None])
        # In an already-covered sleeve interior the gray band is caused
        # partly by incomplete alpha; restore the fabric coverage as well.
        support = vertical[:,None]*smooth(distance/2.7)*inside*cloth_mask*valid
        gain = np.clip(support,0,1)
        corrected[:,:,:3] = np.round(mix(corrected[:,:,:3].astype(np.float32),moving_tone,gain[...,None]))
        alpha = np.maximum(corrected[:,:,3],np.round(mix(corrected[:,:,3].astype(np.float32),255,gain)))
        corrected[:,:,3] = alpha.astype(np.uint8)
    return corrected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work","parts","art"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    meta=json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    rigs=json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    art={name:load_reference(args.parts,args.art,name,meta["crop"],rigs)
         for name in ("idle","bow-01","bow-04")}
    for start,end,frames,a,b in TRANSITIONS:
        for frame in frames:
            file=args.work/f"Bow{meta['frames'][frame]:02d}.png"
            with Image.open(file) as image:
                canvas=np.asarray(image.convert("RGBA"))
            t=smooth((frame-start)/(end-start))
            result=restore(canvas,art[a],art[b],t,meta["crop"])
            Image.fromarray(result).save(file,compress_level=3)


if __name__=="__main__":
    main()
