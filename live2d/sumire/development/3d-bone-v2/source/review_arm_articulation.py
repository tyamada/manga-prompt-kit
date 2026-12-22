"""Compare the articulated palm motion with the previous rig and source art."""
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from palm_gesture import PALM_KEYS
from project_bones import PRESENT, PRESENT_JOINTS
from register_motion_views import ART, ROOT, VERIFY, scale
from review_bow_seam import frame
from review_bow_upper import count_difference, panel
from review_motion_views import read_poses
from review_palm_view_fit import camera

BASE="3256e341"
REL="live2d/sumire/development/3d-bone-v2"
JOINTS=("shoulderR","elbowR","wristR","palmR","MiddleMCPR","MiddleTipR")
FRAMES=(0,29,34,39,48,65,69,74,108)


def value(curve,time):
    for (a,x),(b,y) in zip(curve,curve[1:]):
        if time<=b:
            t=(time-a)/(b-a)
            return x+(y-x)*t*t*(3-2*t)
    return curve[-1][1]


def poses_at(keys,time):
    p=value(PRESENT,time)
    original=np.array([[np.interp(p,PALM_KEYS,[keys[k][name][dim] for k in PALM_KEYS])
                        for dim in (0,1,2)] for name in JOINTS])
    result=original.copy()
    for i,(curve,limit) in enumerate(zip(PRESENT_JOINTS.values(),(7,8,10,8))):
        joint=i if i<3 else 4
        radians=math.radians(limit*value(curve,time))
        c,s=math.cos(radians),math.sin(radians)
        rotation=np.array([[c,-s],[s,c]])
        pivot=result[joint,:2].copy()
        result[joint+1:,:2]=pivot+(result[joint+1:,:2]-pivot)@rotation.T
    return original,result


def overlay(poses,views,view,path):
    indices=(29,34,39,48,65,69,74)
    width,height=221,253
    sheet=Image.new("RGB",(width*len(indices),height*2),"#f6f4f7")
    front=json.loads((ART/"palm-front-landmarks.json").read_text(encoding="utf-8"))
    for i,n in enumerate(indices):
        p=value(PRESENT,n/24)
        held=p>=.86
        if view=="front":
            info=front
            art=Image.open(ART/front["image"]).convert("RGB").resize(front["sample"])
            if not held:
                art=Image.new("RGB",art.size,"#f3f0f3")
            box=(0,105,173,321)
        else:
            name="palm-present" if held else "palm-turn"
            info=views[name][view]
            art=Image.open(ART/(name+".png")).convert("RGB").resize(views[name]["sample"])
            x,y=info["shoulder"]
            box=(x-44,y-17,x+157,y+166)
        plot=art.crop(box)
        plot.thumbnail((211,218),Image.Resampling.LANCZOS)
        ratio=plot.width/(box[2]-box[0])
        anchor=np.asarray(info["shoulder"])-box[:2]
        for j,(part,label,color) in enumerate(zip(poses_at(poses,n/24),("BEFORE","AFTER"),("#88577d","#007670"))):
            x,y=i*width,j*height
            sheet.paste(plot,(x,y+25))
            draw=ImageDraw.Draw(sheet)
            draw.text((x+5,y+7),f"{label} {n/24:.3f} s   {view.upper()}",fill="#352835")
            points=np.array([camera(v-part[0],view) for v in part])/scale(info)+anchor
            points=points*ratio+[x,y+25]
            draw.line([tuple(v) for v in points],fill=color,width=2)
            for a,b in points:
                draw.ellipse((a-2,b-2,a+2,b+2),fill=color)
            a,b=points[2]
            draw.ellipse((a-5,b-5,a+5,b+5),outline=color,width=2)
    sheet.save(path,quality=94,subsampling=0)


def review(before_body,after_body,before_palm,after_palm,out):
    files=("runtime/palm-presentation.motion3.json","runtime/full-body-acceptance.motion3.json",
           "source/projection.csv","source/palm-projection.csv","verification/palm-motion-bones-3d.csv")
    for file in files:
        data=subprocess.check_output(["git","show",f"{BASE}:{REL}/{file}"],cwd=ROOT)
        if data!=(ROOT/file).read_bytes():
            raise ValueError(f"Unexpected base projection change: {file}")
    result={}
    for key,before,after,count in (("body",before_body,after_body,205),("palm",before_palm,after_palm,109)):
        foot=max(count_difference(frame(before,i),frame(after,i),949) for i in range(count))
        idle=count_difference(frame(after,0),frame(after,count-1))
        result[key]=dict(frames=count,sole_difference=foot,idle_return_difference=idle)
        if foot or idle:
            raise ValueError(result)
    with (VERIFY/"arm-control-isolation.csv").open(encoding="utf-8") as f:
        result["isolated_control_cases"]=sum(1 for _ in csv.DictReader(f))
    maximum=max(count_difference(frame(before_body,n),frame(after_body,n)) for n in range(205))
    result["existing_body_max_frame_pixel_difference"]=maximum
    (VERIFY/"arm-articulation-results.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    poses=read_poses(VERIFY/"palm-motion-bones-3d.csv","present","joint")
    views=json.loads((ART/"landmarks.json").read_text(encoding="utf-8"))
    for view in ("front","side","45"):
        overlay(poses,views,view,VERIFY/f"arm-articulation-{view}.jpg")
    panel([[(f"{label} {n/24:.3f}s",frame(folder,n)) for n in FRAMES]
           for label,folder in (("BEFORE",before_palm),("AFTER",after_palm))],
          "arm-articulation-full.jpg",scale=.28)
    panel([[(f"{label} {n/24:.3f}s",frame(folder,n)) for n in FRAMES[1:-1]]
           for label,folder in (("BEFORE",before_palm),("AFTER",after_palm))],
          "arm-articulation-cuff.jpg",box=(14,197,214,462),scale=.89)
    out.mkdir(parents=True,exist_ok=True)
    for n in range(109):
        pair=Image.new("RGB",(1024,1048),"#f6f4f7")
        draw=ImageDraw.Draw(pair)
        for i,(label,folder) in enumerate((("BEFORE",before_palm),("AFTER",after_palm))):
            pair.paste(frame(folder,n),(i*512,24))
            draw.text((i*512+11,5),f"{label}  {n/24:.3f} s  /  {n:03d}",fill="#38283a")
        pair.save(out/f"frame-{n:04}.png")


if __name__=="__main__":
    review(*map(Path,sys.argv[1:]))
