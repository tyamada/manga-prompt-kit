"""Prepare the editable greeting from the v3 PSD layers and author its curves."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import cv2
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

FPS = 60
LAST = 162
REST_WRIST = np.array([202.44, 523.64])
CURVES = {
    "ParamNagiV3Body":[(0,0),(20,0),(69,0),(106,0),(146,0),(162,0)],
    "ParamNagiV3ShoulderR":[(0,0),(9,0),(27,12),(45,1),(60,13.5),(81,13.5),(94,13),(110,6),(119,1),(131,5),(149,0),(162,0)],
    "ParamNagiV3ElbowR":[(0,0),(12,0),(27,13),(43,56),(60,141),(81,141),(96,135),
                        (109,108),(125,62),(146,8),(153,0),(162,0)],
    "ParamNagiV3WristR":[(0,0),(20,0),(43,3),(62,-5),(72,15),(83,-12),(94,13),
                        (105,-4),(123,-6),(144,1),(153,0),(162,0)],
    "ParamNagiV3PalmR":[(0,0),(39,0),(44,1),(116,1),(123,0),(162,0)],
    "ParamNagiV4ForearmPerspective":[(0,0),(24,0),(60,1),(90,1),(132,0),(162,0)],
    "ParamNagiV6ElbowCloth":[(0,0),(9,0),(18,1),(26,1),(35,0),(162,0)],
}
STAGES = [0,20,38,53,65,72,83,94,112,127,145,162]


def hand_pixels(psd,name):
    layer=next(layer for layer in psd if layer.name==name)
    figure=Image.new("RGBA",(640,1024))
    pixels=layer.topil().convert("RGBA")
    figure.paste(pixels,(layer.left,layer.top))
    return figure


def separate_bodice(idle):
    """Keep the shirt folds inside the right armhole on the torso."""
    sleeve=next(layer for layer in idle if layer.name=="UpperSleeve_R")
    y,x=np.indices((1024,640))
    # Trace the armhole on the idle fabric. The chest-side fleck past the
    # front lock and the bloused fold below the shoulder belong to the body.
    edge=np.interp(y[:,0],[220,238,250,270,290,316,337,354,377,397],
                   [254,259,251,251,257,257,252,248,245,243])[:,None]
    pixels=np.asarray(hand_pixels(idle,sleeve.name)).copy()
    bodice=(x>=edge)&(y<365)
    split=(("ChestAtArmhole_R",bodice),("UpperSleeve_R",~bodice))
    i=list(idle).index(sleeve)
    idle.remove(sleeve)
    for name, mask in split:
        art=pixels.copy()
        art[~mask]=0
        image=Image.fromarray(art)
        bounds=image.getbbox()
        layer=PixelLayer.frompil(image.crop(bounds),parent=idle,name=name,left=bounds[0],top=bounds[1])
        idle.remove(layer)
        idle.insert(i,layer)
        i+=1



def underarm(parts,idle):
    """Restore the back hair and blouse revealed by the moving upper arm."""
    cover=Image.new("RGBA",(640,1024))
    for label in ("UpperSleeve_R","ForeSleeve_R","Cuff_R","ForeSleeve_ElbowOverlap_R"):
        cover=Image.alpha_composite(cover,hand_pixels(idle,label))
    recovered=np.zeros((1024,640,4),dtype=np.uint8)
    for pose in ("wave-02","wave-04","wave-03"):
        stage=PSDImage.open(parts/"psd"/(pose+".psd"))
        plate=Image.new("RGBA",(640,1024))
        for label in ("RearHair","Blouse","Blouse_UnderLocks","SideLock_R"):
            plate=Image.alpha_composite(plate,hand_pixels(stage,label))
        sample=np.asarray(plate)
        # Prefer the coherent fully raised drawing to pieces of antialiased
        # contours from three different drawings.
        valid=sample[...,3]>=172
        recovered[valid]=sample[valid]
    old=np.asarray(cover)[...,3]
    y,x=np.indices(old.shape)
    # Bridge the actual cut edge, including the thin partially transparent
    # band of the idle sleeve. Keep the added color inside the idle figure.
    inside_idle=np.asarray(idle.composite(force=True).convert("RGBA"))[...,3]>=245
    sleeve_edge=cv2.dilate((old>32).astype(np.uint8),np.ones((9,9),np.uint8))>0
    exposed=sleeve_edge&inside_idle&(x>195)&(x<286)&(y>231)&(y<454)
    known=recovered[...,3]>=172
    closed=cv2.morphologyEx(known.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    expanded=cv2.dilate(closed,np.ones((3,3),np.uint8))>0
    support=known|expanded
    _,nearest=cv2.distanceTransformWithLabels((~known).astype(np.uint8),cv2.DIST_L2,5,
                                              labelType=cv2.DIST_LABEL_PIXEL)
    colors=np.zeros((int(nearest.max())+1,3),dtype=np.uint8)
    colors[nearest[known]]=recovered[known,:3]
    under=np.zeros_like(recovered)
    reveal=exposed&support
    under[reveal,:3]=colors[nearest[reveal]]
    under[reveal,3]=255
    restored=Image.fromarray(under)
    loc=restored.getbbox()
    fill=PixelLayer.frompil(restored.crop(loc),parent=idle,name="TorsoHair_UnderRaisedArm_R",left=loc[0],top=loc[1])
    idle.remove(fill)
    idle.insert(0,fill)

def prime_psd(parts,work):
    idle=PSDImage.open(parts/"psd"/"idle.psd")
    wave=PSDImage.open(parts/"psd"/"wave-03.psd")
    points=json.loads((parts/"verification.json").read_text(encoding="utf-8"))
    wave_wrist=np.array(points["wave-03"]["arm_pivots_px"]["R"]["wrist"])
    rested=hand_pixels(idle,"Hand_R")
    raised=hand_pixels(wave,"Hand_R")
    def direction(im,pivot):
        y,x=np.where(np.asarray(im)[...,3]>120)
        delta=np.array([x.mean(),y.mean()])-pivot
        return math.atan2(delta[1],delta[0])
    angle=direction(raised,wave_wrist)-direction(rested,REST_WRIST)
    c,s=math.cos(angle),math.sin(angle)
    # Native mesh rotation later follows the cuff. At import, both painted
    # palms share the same wrist axis and hand direction.
    linear=np.array([[c,-s],[s,c]])/.94
    offset=wave_wrist-linear@REST_WRIST
    aligned=raised.transform((640,1024),Image.Transform.AFFINE,
                              (*linear[0],offset[0],*linear[1],offset[1]),
                              Image.Resampling.BICUBIC)
    area=aligned.getbbox()
    PixelLayer.frompil(aligned.crop(area),parent=idle,name="Wave_Hand_R",left=area[0],top=area[1])
    separate_bodice(idle)
    underarm(parts,idle)
    # Use the original painted sleeve under the existing mesh and front hair.
    shoulder = np.asarray(hand_pixels(wave,"UpperSleeve_R")).copy()
    y,x = np.indices(shoulder.shape[:2],dtype=float)
    across = np.clip((x-232)/14,0,1)
    below = np.clip((354-y)/31,0,1)
    feather = across**2*(3-2*across)*below**2*(3-2*below)
    shoulder[...,3] = np.rint(shoulder[...,3]*feather).astype(np.uint8)
    cloth = Image.fromarray(shoulder)
    bounds = cloth.getbbox()
    layer = PixelLayer.frompil(cloth.crop(bounds),parent=idle,name="Wave_ShoulderCloth_R",
                               left=bounds[0],top=bounds[1])
    idle.remove(layer)
    front_lock = next(item for item in idle if item.name=="SideLock_R")
    idle.insert(list(idle).index(front_lock)+1,layer)
    # Take the light cloth from just beside the rounded fold in wave-03.
    # This local overlap has a soft perimeter and is keyed only at deep bend.
    paint=np.asarray(hand_pixels(wave,"ForeSleeve_R"))
    source=paint[309:330,205:223]
    cloth=source[(source[...,3]>200)&(source[...,0]>177)]
    if not len(cloth):
        raise ValueError("The wave-03 sleeve swatch is empty")
    tone=np.median(cloth[:,:3],axis=0)
    gy,gx=np.indices((33,25),dtype=float)
    ramp=np.maximum(0,1-((gx-12)/11)**2-((gy-16)/15)**2)
    patch=np.zeros((33,25,4),dtype=np.uint8)
    patch[...,:3]=np.clip(tone+(gx[...,None]-12)*.31,0,255).astype(np.uint8)
    patch[...,3]=np.rint(np.minimum(1,ramp*2.7)*255).astype(np.uint8)
    PixelLayer.frompil(Image.fromarray(patch),parent=idle,name="ElbowInnerCloth_R",left=207,top=390)
    idle.save(work/"nagi-v3-greeting-input.psd")


def motion(work):
    curves=[]
    segment_total=point_total=0
    for key,points in CURVES.items():
        segments=[0,points[0][1]]
        for (a,v),(b,w) in zip(points,points[1:]):
            if v==w:
                segments += [0,b/FPS,w]
                point_total+=1
            else:
                segments += [1,(a+(b-a)/3)/FPS,v,(b-(b-a)/3)/FPS,w,b/FPS,w]
                point_total+=3
            segment_total+=1
        point_total+=1
        curves.append({"Target":"Parameter","Id":key,"Segments":segments})
    doc={"Version":3,"Meta":{"Duration":LAST/FPS,"Fps":FPS,"Loop":False,
        "AreBeziersRestricted":True,"CurveCount":len(curves),"TotalSegmentCount":segment_total,
        "TotalPointCount":point_total,"UserDataCount":0,"TotalUserDataSize":0,"FadeInTime":0,"FadeOutTime":0},
        "Curves":curves}
    (work/"greeting.motion3.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8",newline="\n")


def sample(points,f):
    for (a,v),(b,w) in zip(points,points[1:]):
        if f<=b:
            u=max(0,min(1,(f-a)/(b-a)))
            return v+(w-v)*u*u*(3-2*u)
    return points[-1][1]


def samples(work):
    for name,frames in (("frames.csv",range(0,LAST+1,2)),("frames-60fps.csv",range(LAST+1)),("stages.csv",STAGES)):
        with (work/name).open("w",newline="",encoding="ascii") as out:
            writer=csv.writer(out)
            for i in frames:
                writer.writerow(round(sample(path,i),6) for path in CURVES.values())
    (work/"frame-info.json").write_text(json.dumps({"parameters":list(CURVES),"stages":STAGES})+"\n")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("parts",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    prime_psd(args.parts,args.work)
    motion(args.work)
    samples(args.work)


if __name__=="__main__":
    main()
