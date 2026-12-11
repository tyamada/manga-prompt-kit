"""Restore the small center-left hem interruption during the right shift."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FRAMES = range(61,66)
ROWS = np.arange(566,581)
COLS = np.arange(300,343)


def gap_left(image,x0,y0):
    row=image[587-y0,300-x0:346-x0,3]
    return int(np.flatnonzero(row<55)[0])+300


def fabric(image):
    color=image[:,:,:3].astype(np.float32)
    # The blue-gray skirt is darker and cooler than the thigh beneath it.
    saturation=color[:,:,0]-color[:,:,2]
    return np.clip((16-saturation)/20,0,1)*np.clip((158-color.max(axis=2))/60,0,1)


def lookup(image,x,y):
    coordinates=np.dstack(np.meshgrid(x,y)).astype(np.float32)
    return cv2.remap(image,coordinates,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def registered(reference,shift,x0,y0):
    x=COLS-x0+shift
    tile=lookup(reference,x,ROWS-y0).astype(np.float32)
    guide=lookup(reference,x,np.array([562,563,564,565])-y0)[:,:,:3].mean(axis=0)
    return tile,guide


def repair(current,refs,frame,crop):
    x0,y0,_,_=crop
    edge=gap_left(current,x0,y0)
    progress=(frame-53)/15
    t=progress*progress*(3-2*progress)
    a,b=(registered(ref,gap_left(ref,x0,y0)-edge,x0,y0) for ref in refs)
    first,last=a[0],b[0]
    first_fabric=fabric(first)*np.clip((first[:,:,3]-140)/105,0,1)
    last_fabric=fabric(last)*np.clip((last[:,:,3]-140)/105,0,1)
    eligible_first=first_fabric*(1-t)
    eligible_last=last_fabric*t
    coverage=eligible_first+eligible_last
    donor=(first[:,:,:3]*eligible_first[...,None]+last[:,:,:3]*eligible_last[...,None]) / np.maximum(coverage[...,None],.01)

    original=current[np.ix_(ROWS-y0,COLS-x0)].astype(np.float32)
    upper=current[np.ix_(np.arange(562,566)-y0,COLS-x0)][:,:,:3].mean(axis=0)
    guide=(1-t)*a[1]+t*b[1]
    # Keep the current fold's color and let the registered hem contribute its edge.
    donor+=np.clip(upper-guide,-13,13)
    warm=np.clip((original[:,:,0]-original[:,:,2]-5)/20,0,1)
    width=(COLS>=edge-12)&(COLS<edge+4)
    opacity=original[:,:,3]>90
    intrusion=np.uint8((warm>.58)&(coverage>.54)&(COLS[None,:]<edge)&opacity)
    # Include the antialiased rim of the incorrect cut, while using the
    # reference fabric support to keep the normal small fold step.
    surround=cv2.dilate(intrusion,np.ones((5,9),dtype=np.uint8)).astype(np.float32)
    surround=cv2.GaussianBlur(surround,(3,3),.55)
    weight=np.clip(coverage*1.20,0,1)*np.maximum(warm,surround)*width[None,:]*opacity
    rgb=np.clip(np.rint(original[:,:,:3]+(donor-original[:,:,:3])*weight[...,None]),0,255)
    corrected=current.copy()
    corrected[np.ix_(ROWS-y0,COLS-x0,np.arange(3))]=rgb.astype(np.uint8)
    donor_alpha=(first[:,:,3]*eligible_first+last[:,:,3]*eligible_last)/np.maximum(coverage,.01)
    alpha=np.maximum(original[:,:,3],original[:,:,3]+(donor_alpha-original[:,:,3])*weight)
    corrected[np.ix_(ROWS-y0,COLS-x0,[3])]=np.rint(alpha[:,:,None]).astype(np.uint8)
    return corrected


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("art",type=Path)
    args=parser.parse_args()
    meta=json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    crop=tuple(meta["crop"])
    refs=[]
    for name in ("shift-03","shift-04"):
        with Image.open(args.art/(name+".png")) as image:
            refs.append(np.asarray(image.convert("RGBA").crop(crop)))
    for frame in FRAMES:
        file=args.work/f"Shift{meta['frames'][frame]:03d}.png"
        with Image.open(file) as image:
            art=np.asarray(image.convert("RGBA"))
        result=repair(art,refs,frame,crop)
        Image.fromarray(result).save(file,compress_level=3)


if __name__=="__main__":
    main()
