"""Restore registered ink at the two cuffs and fingertips during center passage."""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage

V1=Path(__file__).resolve().parents[2]/"nagi-fullbody-new-art-v3-shift-rig-v1"
sys.path.insert(0,str(V1/"source"))
from prepare_shift import CROP, X,Y,X0,Y0, Pose, flow_for,inverse_flow,smooth

FRAMES=range(42,50)
SIDES=("R","L")


def premultiply(rgba):
    values=rgba.astype(np.float32)/255
    values[:,:,:3]*=values[:,:,3:4]
    return values


def straight(image):
    rgb=image[:,:,:3]/np.maximum(image[:,:,3:4],1e-6)
    return np.uint8(np.rint(np.clip(np.dstack((rgb,image[:,:,3])),0,1)*255))


def hand_mask(parts,name,side):
    path=parts/"psd"/(name+".psd")
    mask=Image.new("L",(CROP[2]-X0,CROP[3]-Y0))
    keep={"Cuff_"+side,"Hand_"+side}
    for layer in PSDImage.open(path):
        if layer.name in keep:
            alpha=layer.topil().convert("RGBA").getchannel("A")
            mask.paste(255,(layer.left-X0,layer.top-Y0,layer.right-X0,layer.bottom-Y0),alpha)
    return np.asarray(mask)


def registered(image,mapping,interpolation):
    return cv2.remap(image,mapping,None,interpolation,borderMode=cv2.BORDER_CONSTANT)


def refine(raw,refs,mask_sets,flows,t,amount):
    index=0 if t<.5 else 1
    mapping=inverse_flow(flows[index],t if index==0 else 1-t)
    # Sample the cuff and fingers from one registered drawing, then apply
    # a restrained restoration of the original ink softened by subpixel sampling.
    donor=registered(premultiply(refs[index].raw),mapping,cv2.INTER_CUBIC)
    donor=np.clip(donor,0,1)
    donor[:,:,:3]=np.minimum(donor[:,:,:3],donor[:,:,3:4])
    draft=premultiply(raw)
    result=draft.copy()
    y=Y+Y0
    x=X+X0
    detail=donor-cv2.GaussianBlur(donor,(0,0),.68)
    sharp=np.clip(donor+detail*np.array([.26,.26,.26,.12],dtype=np.float32),0,1)
    sharp[:,:,:3]=np.minimum(sharp[:,:,:3],sharp[:,:,3:4])
    for side,mask in zip(SIDES,mask_sets[index]):
        target=registered(mask,mapping,cv2.INTER_LINEAR)
        core=np.uint8(target>100)
        support=cv2.dilate(core,np.ones((9,9),np.uint8)).astype(np.float32)
        support=cv2.GaussianBlur(support,(5,5),.85)
        width=smooth((224-x)/4) if side=="R" else smooth((x-399)/4)
        region=support*width*smooth((y-486)/10)*smooth((602-y)/7)
        weight=(amount*region)[...,None]
        result+=(sharp-draft)*weight
    return straight(result)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("work","art","parts"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    data=json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    refs=tuple(Pose(args.art,args.parts,name) for name in ("shift-02","shift-03"))
    masks=tuple([hand_mask(args.parts,name,side) for side in SIDES]
                for name in ("shift-02","shift-03"))
    flows=flow_for(*refs),flow_for(*refs[::-1])
    for frame in FRAMES:
        path=args.work/f"Shift{data['frames'][frame]:03d}.png"
        with Image.open(path) as image:
            raw=np.asarray(image.convert("RGBA"))
        t=float(smooth((frame-38)/15))
        amount=float(smooth((frame-41)/3)*smooth((50-frame)/3))
        corrected=refine(raw,refs,masks,flows,t,amount)
        Image.fromarray(corrected).save(path,compress_level=3)


if __name__=="__main__":
    main()
