"""Compare the individual-finger presentation and its three-view bone guides."""
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from finger_cutouts import FINGERS, LIMITS
from palm_gesture import PALM_KEYS
from project_bones import PRESENT, PRESENT_DIGITS, PRESENT_JOINTS
from register_motion_views import ART, ROOT, VERIFY, scale
from review_arm_articulation import value
from review_bow_seam import frame
from review_bow_upper import count_difference, panel
from review_motion_views import read_poses
from review_palm_view_fit import camera

BASE="94d001d0"
REL="live2d/sumire/development/3d-bone-v2"
CHAIN=("shoulderR","elbowR","wristR","palmR")
DIGITS={f:tuple(f+s+"R" for s in (("CMC","MCP","IP","Tip") if f=="Thumb" else ("MCP","PIP","DIP","Tip")))
        for f in FINGERS}
COLORS=("#e05779","#b87a20","#087773","#5667a3","#9156a0")
SAMPLES=(29,34,39,48,65,69,74)


def guides(keys,time):
    p=value(PRESENT,time)
    names=(*CHAIN,*(n for row in DIGITS.values() for n in row))
    points={n:np.array([np.interp(p,PALM_KEYS,[keys[k][n][a] for k in PALM_KEYS]) for a in range(3)])
            for n in names}
    # Carry the previous four arm controls forward in both comparisons.
    pivots=("shoulderR","elbowR","wristR","MiddleMCPR")
    for i,(pivot,curve,limit) in enumerate(zip(pivots,PRESENT_JOINTS.values(),(7,8,10,8))):
        a=math.radians(limit*value(curve,time))
        c,s=math.cos(a),math.sin(a)
        rotation=np.array([[c,-s],[s,c]])
        downstream=names[i+1:] if i<3 else tuple(n for f in FINGERS[1:] for n in DIGITS[f])
        for name in downstream:
            center=points[pivot][:2]
            points[name][:2]=center+rotation@(points[name][:2]-center)
    after={n:p.copy() for n,p in points.items()}
    # A 3D guide flexes at the existing digit roots using the palm's across
    # axis. Cubism uses the corresponding individually keyed 2D cutouts.
    across=points["IndexMCPR"]-points["LittleMCPR"]
    across/=np.linalg.norm(across)
    for f,limit,curve in zip(FINGERS,LIMITS,PRESENT_DIGITS.values()):
        a=math.radians(limit*value(curve,time))
        root=points[DIGITS[f][0]]
        for node in DIGITS[f][1:]:
            v=points[node]-root
            after[node]=root+v*math.cos(a)+np.cross(across,v)*math.sin(a)+across*np.dot(across,v)*(1-math.cos(a))
    return points,after


def overlays(keys):
    views=json.loads((ART/"landmarks.json").read_text(encoding="utf-8"))
    front=json.loads((ART/"palm-front-landmarks.json").read_text(encoding="utf-8"))
    for view in ("front","side","45"):
        sheet=Image.new("RGB",(224*len(SAMPLES),434),"#f6f4f7")
        for i,n in enumerate(SAMPLES):
            time=n/24
            held=value(PRESENT,time)>=.86
            name="palm-present" if held else "palm-turn"
            if view=="front":
                info=front
                art=Image.open(ART/front["image"]).convert("RGB").resize(front["sample"])
                if not held:
                    art=Image.new("RGB",art.size,"#f3f0f3")
                box=(0,112,173,313)
            else:
                mark=views[name]
                info=mark[view]
                art=Image.open(ART/f"{name}.png").convert("RGB").resize(mark["sample"])
                x,y=info["shoulder"]
                box=(x-42,y-17,x+167,y+153)
            crop=art.crop(box)
            crop.thumbnail((214,188),Image.Resampling.LANCZOS)
            ratio=crop.width/(box[2]-box[0])
            origin=np.asarray(info["shoulder"])-box[:2]
            for j,(label,pose) in enumerate(zip(("BEFORE","AFTER"),guides(keys,time))):
                x,y=i*224,j*217
                sheet.paste(crop,(x,y+24))
                draw=ImageDraw.Draw(sheet)
                draw.text((x+6,y+6),f"{label} {time:.3f} s  /  {view.upper()}",fill="#372838")
                position={n:tuple((camera(v-pose[CHAIN[0]],view)/scale(info)+origin)*ratio+[x,y+24])
                          for n,v in pose.items()}
                draw.line([position[n] for n in CHAIN],fill="#52475d",width=3)
                for f,color in zip(FINGERS,COLORS):
                    line=[position[n] for n in DIGITS[f]]
                    draw.line(line,fill=color,width=2)
                    a,b=line[-1]
                    draw.ellipse((a-2,b-2,a+2,b+2),fill=color)
                a,b=position["wristR"]
                draw.ellipse((a-4,b-4,a+4,b+4),outline="#52475d",width=2)
        sheet.save(VERIFY/f"finger-articulation-{view}.jpg",quality=95,subsampling=0)


def compare(before,after,isolated,paired):
    for name in ("palm-articulation.motion3.json","full-body-acceptance.motion3.json"):
        previous=subprocess.check_output(["git","show",f"{BASE}:{REL}/runtime/{name}"],cwd=ROOT)
        if previous!=(ROOT/"runtime"/name).read_bytes():
            raise ValueError("Existing motion data changed")
    idle=count_difference(frame(after,0),frame(after,108))
    shoes=max(count_difference(frame(before,n),frame(after,n),949) for n in range(109))
    lower=max(count_difference(frame(before,n),frame(after,n),560) for n in range(109))
    if idle or shoes or lower:
        raise ValueError(f"Idle, feet and lower body: {idle}, {shoes}, {lower}")
    with (VERIFY/"finger-control-isolation.csv").open(encoding="utf-8") as f:
        tests=list(csv.DictReader(f))
    result=dict(baseline=BASE,frames=109,fps=24,idle_return_rgb_pixels=idle,shoe_rgb_pixels=shoes,
        lower_body_rgb_pixels=lower,isolated_controls=len(tests),
        min_tested_finger_delta_px=min(float(t["digit_delta_px"]) for t in tests),
        max_other_finger_delta_px=max(float(t["other_digit_max_px"]) for t in tests),
        max_upstream_delta_px=max(float(t["palm_cuff_arm_and_shoe_max_px"]) for t in tests))
    (VERIFY/"finger-articulation-results.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    keys=read_poses(VERIFY/"palm-motion-bones-3d.csv","present","joint")
    overlays(keys)
    panel([[(f"{label} {n/24:.3f}s",frame(folder,n)) for n in (0,*SAMPLES,108)]
           for label,folder in (("BEFORE",before),("AFTER",after))],
          "finger-articulation-full.jpg",scale=.29)
    panel([[(f"{label} {n/24:.3f}s",frame(folder,n)) for n in SAMPLES]
           for label,folder in (("BEFORE",before),("AFTER",after))],
          "finger-articulation-cuff.jpg",box=(35,240,195,462),scale=.88)
    panel([[(f"{f} {title}",frame(isolated,(2*i+1+j)*6)) for i,f in enumerate(FINGERS)]
           for j,title in enumerate(("EXTEND","CURL"))],
          "finger-articulation-controls.jpg",box=(47,284,166,375),scale=1.55)
    paired.mkdir(parents=True,exist_ok=True)
    for n in range(109):
        pair=Image.new("RGB",(1024,1048),"#f6f4f7")
        draw=ImageDraw.Draw(pair)
        for i,(label,folder) in enumerate((("BEFORE",before),("AFTER",after))):
            pair.paste(frame(folder,n),(i*512,24))
            draw.text((i*512+8,5),f"{label}  {n/24:.3f} s  /  {n:03d}",fill="#38283a")
        pair.save(paired/f"frame-{n:04}.png")


if __name__=="__main__":
    compare(*map(Path,sys.argv[1:]))
