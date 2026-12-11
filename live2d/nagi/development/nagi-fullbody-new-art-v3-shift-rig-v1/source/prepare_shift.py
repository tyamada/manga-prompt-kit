"""Register and render the five v3 weight-shift drawings."""
import argparse
from bisect import bisect_left
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage

FPS = 30
KEYS = ((0,"idle"),(4,"idle"),(15,"shift-01"),(28,"shift-02"),(38,"shift-02"),
        (53,"shift-03"),(68,"shift-04"),(77,"shift-04"),(93,"idle"),(102,"idle"))
CROP = (162,42,480,988)
X0,Y0,X1,Y1 = CROP
W,H = X1-X0,Y1-Y0
X,Y = np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
GRID = np.dstack((X,Y))
SHOE_FADE = np.clip((922-(Y+Y0))/112,0,1)[...,None]


def blend(a,b,t):
    return a+(b-a)*t


def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)


def remap(image,mapping,border=0):
    return cv2.remap(image,mapping,None,cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT,borderValue=border)


def matte_distance(alpha):
    solid=np.uint8(alpha>.5)
    return (cv2.distanceTransform(solid,cv2.DIST_L2,5)-
            cv2.distanceTransform(1-solid,cv2.DIST_L2,5))


class Pose:
    def __init__(self,art,parts,name):
        with Image.open(art/(name+".png")) as im:
            rgba=im.convert("RGBA")
            left,top,right,bottom=rgba.getchannel("A").getbbox()
            if not (X0<=left and Y0<=top and right<=X1 and bottom<=Y1):
                raise ValueError(f"Artwork exceeds crop: {name}")
            self.raw=np.array(rgba.crop(CROP))
        self.boxes={layer.name:layer.bbox for layer in PSDImage.open(parts/"psd"/(name+".psd"))}
        self.alpha=self.raw[:,:,3].astype(np.float32)/255
        self.color=self.raw[:,:,:3].astype(np.float32)*self.alpha[...,None]
        self.distance=matte_distance(self.alpha)
        background=np.array([236,237,242],dtype=np.float32)
        gray=cv2.cvtColor(np.uint8(self.color+background*(1-self.alpha[...,None])),cv2.COLOR_RGB2GRAY)
        self.gray=gray

    def sample(self,mapping):
        alpha=remap(self.alpha,mapping)
        color=remap(self.color,mapping)/np.maximum(alpha[...,None],1e-5)
        dist=remap(self.distance,mapping,-128)
        return color,alpha,dist


def centers(box):
    return np.array([(box[0]+box[2])/2,(box[1]+box[3])/2],dtype=np.float32)


def anchor_flow(a,b):
    # Seed correspondence of small details that can otherwise be mistaken
    # for adjacent fingers or skirt folds by the optical registration.
    flow=np.zeros_like(GRID)
    weight=np.zeros_like(X)
    for name,spread in (
        ("Eye_R",(23,15)),("Eye_L",(23,15)),("Mouth",(20,14)),("Ribbon",(49,31)),
        ("Cuff_R",(19,22)),("Cuff_L",(19,22)),("Hand_R",(23,36)),("Hand_L",(23,36)),
        ("Skirt",(95,89)),("FaceSkin",(50,62)),
    ):
        origin=centers(a.boxes[name])
        target=centers(b.boxes[name])
        distance=((X+X0-origin[0])/spread[0])**2+((Y+Y0-origin[1])/spread[1])**2
        confidence=np.exp(-distance*1.5)
        flow+=confidence[...,None]*(target-origin)
        weight+=confidence
    return flow/np.maximum(weight[...,None],.25)


def flow_for(a,b):
    seed=anchor_flow(a,b)
    engine=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    engine.setFinestScale(0)
    result=engine.calc(a.gray,b.gray,seed.copy())
    result=cv2.GaussianBlur(result,(0,0),1.65)
    return np.clip(result,-42,42)*SHOE_FADE


def inverse_flow(flow,t):
    coordinates=GRID.copy()
    for _ in range(5):
        coords=GRID-remap(flow,coordinates)*t
        coordinates=blend(coordinates,coords,.76)
    return coordinates


def hand_focus(a,b,t):
    mask=np.zeros_like(X)
    for side in ("R","L"):
        ab=a.boxes["Hand_"+side]
        bb=b.boxes["Hand_"+side]
        cx,cy=blend(centers(ab),centers(bb),t)
        radius=np.hypot((X+X0-cx)/32,(Y+Y0-cy+9)/57)
        mask=np.maximum(mask,1-smooth((radius-.70)/.34))
    return mask


def composite(a,b,flows,t):
    ca,aa,da=a.sample(inverse_flow(flows[0],t))
    cb,ab,db=b.sample(inverse_flow(flows[1],1-t))
    # The registered image supplies one set of high-frequency lines.
    # Blend broad shading only on fabric/skin with coverage in both cels.
    sharp=float(t>=.5)
    owner,other=(ca,cb) if sharp==0 else (cb,ca)
    alpha_owner,alpha_other=(aa,ab) if sharp==0 else (ab,aa)
    dist_owner,dist_other=(da,db) if sharp==0 else (db,da)
    overlap=(np.minimum(aa,ab)>.96).astype(np.float32)
    mask=cv2.GaussianBlur(overlap,(0,0),2)
    center=hand_focus(a,b,t)
    shade_weight=.72*(1-center*.70)*mask*abs(t-sharp)
    low_owner=cv2.GaussianBlur(owner*overlap[...,None],(0,0),4)
    low_other=cv2.GaussianBlur(other*overlap[...,None],(0,0),4)
    normalization=cv2.GaussianBlur(overlap,(0,0),4)
    correction=(low_other-low_owner)/np.maximum(normalization[...,None],.1)
    correction=np.clip(correction,-32,32)
    color=np.clip(owner+correction*shade_weight[...,None],0,255)
    # On shared outlines use one painted edge, including enclosed gaps
    # between fingers. Interpolate narrow mismatches in other silhouettes.
    dist=blend(da,db,t)
    keep=smooth((np.abs(da-db)-1.0)/3.5)*.75
    keep=np.maximum(keep,center)
    distance=blend(dist,dist_owner,keep)
    coverage=np.clip(distance*.65+.5,0,1)
    coverage=blend(coverage,alpha_owner,np.maximum(center,.55))
    coverage*=np.maximum(aa,ab)>.015
    color=np.where((alpha_owner>.035)[...,None],color,other)
    return np.uint8(np.rint(np.dstack((color,coverage*255))))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("art","parts","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    poses={name:Pose(args.art,args.parts,name) for name in dict.fromkeys(name for _,name in KEYS)}
    pairs={(a,b):(flow_for(poses[a],poses[b]),flow_for(poses[b],poses[a]))
           for (_,a),(_,b) in zip(KEYS,KEYS[1:]) if a!=b}
    frames,sprites,saved=[],[],{}
    times=[t for t,_ in KEYS]
    for i in range(times[-1]+1):
        upper=bisect_left(times,i)
        if times[upper]==i:
            name=KEYS[upper][1]
        else:
            start,a=KEYS[upper-1]
            end,b=KEYS[upper]
            name=a if a==b else None
        if name in saved:
            frames.append(saved[name])
            continue
        if name is not None:
            pixels=poses[name].raw
        else:
            t=float(smooth((i-start)/(end-start)))
            pixels=composite(poses[a],poses[b],pairs[a,b],t)
        index=len(sprites)
        if name is not None:
            saved[name]=index
        tag=f"Shift{index:03d}"
        Image.fromarray(pixels).save(args.work/(tag+".png"),compress_level=3)
        sprites.append((tag,X0,Y0))
        frames.append(index)
    with (args.work/"sprites.csv").open("w",encoding="ascii",newline="") as f:
        csv.writer(f).writerows(sprites)
    (args.work/"frames.json").write_text(json.dumps({"fps":FPS,"frames":frames,"keys":KEYS,
         "canvas":[640,1024],"crop":CROP},indent=2)+"\n",encoding="utf-8")
    segments=[0,0]
    for frame,index in enumerate(frames[1:],1):
        segments.extend((2,frame/FPS,index))
    motion={"Version":3,"Meta":{"Duration":times[-1]/FPS,"Fps":FPS,"Loop":False,
             "AreBeziersRestricted":True,"CurveCount":1,"TotalSegmentCount":times[-1],
             "TotalPointCount":times[-1]+1,"UserDataCount":0,"TotalUserDataSize":0,
             "FadeInTime":0,"FadeOutTime":0},
            "Curves":[{"Target":"Parameter","Id":"ParamNagiShiftFrame","Segments":segments}]}
    (args.work/"shift.motion3.json").write_text(json.dumps(motion,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
