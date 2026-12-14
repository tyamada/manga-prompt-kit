"""Prepare the editable greeting from the v3 PSD layers and author its curves."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

FPS = 60
LAST = 162
REST_WRIST = np.array([202.44, 523.64])
CURVES = {
    "ParamNagiV3Body":[(0,0),(20,0),(69,0),(106,0),(146,0),(162,0)],
    "ParamNagiV3ShoulderR":[(0,0),(9,0),(27,12),(45,1),(55,5),(65,14),(94,13),(110,6),(119,1),(131,5),(149,0),(162,0)],
    "ParamNagiV3ElbowR":[(0,0),(12,0),(27,13),(43,56),(64,141),(81,141),(96,135),
                        (109,108),(125,62),(146,8),(153,0),(162,0)],
    "ParamNagiV3WristR":[(0,0),(20,0),(43,3),(62,-5),(72,15),(83,-12),(94,13),
                        (105,-4),(123,-6),(144,1),(153,0),(162,0)],
    "ParamNagiV3PalmR":[(0,0),(39,0),(44,1),(116,1),(123,0),(162,0)],
}
STAGES = [0,20,38,53,65,72,83,94,112,127,145,162]


def hand_pixels(psd,name):
    layer=next(layer for layer in psd if layer.name==name)
    figure=Image.new("RGBA",(640,1024))
    pixels=layer.topil().convert("RGBA")
    figure.paste(pixels,(layer.left,layer.top))
    return figure



def underarm(parts,idle):
    """Restore the back hair and blouse revealed by the moving upper arm."""
    cover=Image.new("RGBA",(640,1024))
    for label in ("UpperSleeve_R","ForeSleeve_R","Cuff_R","ForeSleeve_ElbowOverlap_R"):
        cover=Image.alpha_composite(cover,hand_pixels(idle,label))
    recovered=Image.new("RGBA",(640,1024))
    for pose in ("wave-02","wave-04","wave-03"):
        stage=PSDImage.open(parts/"psd"/(pose+".psd"))
        for label in ("RearHair","Blouse","Blouse_UnderLocks","SideLock_R"):
            recovered=Image.alpha_composite(recovered,hand_pixels(stage,label))
    under=np.asarray(recovered).copy()
    old=np.asarray(cover)[...,3]
    y,x=np.indices(old.shape)
    exposed=(old>90)&(x>195)&(x<286)&(y>231)&(y<454)
    under[~exposed]=0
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
    underarm(parts,idle)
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
    for name,frames in (("frames.csv",range(0,LAST+1,2)),("stages.csv",STAGES)):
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
