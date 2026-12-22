"""Measure the three-view forearm fit and compare it with Core's frontal frames."""
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from audit_palm_depth import motion_value, validate_csv
from palm_gesture import ARM, PALM_KEYS, skeleton
from register_motion_views import ART, ROOT, VERIFY, scale
from review_bow_seam import frame
from review_bow_upper import count_difference, panel
from review_motion_views import read_poses

BASE="16aabf75"
REL="live2d/sumire/development/3d-bone-v2"
CHAIN=(*ARM,"MiddleTipR")
MARKS=("shoulder","elbow","wrist","palm","middle_tip")
VIEWS=("front","side","45")
NAMES=("upper","forearm","wrist_to_palm","palm_to_middle_tip")


def camera(v,view):
    x,y,z=v
    if view=="front":
        return np.array([x,y])
    if view=="side":
        return np.array([z,y])
    return np.array([(x+z)/math.sqrt(2),y])


def project(points,view):
    return np.array([camera(points[n]-points[CHAIN[0]],view) for n in CHAIN])


def interpolate(poses,p):
    return {n:np.array([np.interp(p,PALM_KEYS,[poses[k][n][axis] for k in PALM_KEYS])
                        for axis in (0,1,2)]) for n in CHAIN}


def art_vector(art,a,b):
    return (np.asarray(art[b])-art[a])*scale(art)


def angle(v):
    return round(math.degrees(math.atan2(v[1],v[0])),3)


def measure(views,before,after):
    front=json.loads((ART/"palm-front-landmarks.json").read_text(encoding="utf-8"))
    rows=[]
    residuals=[]
    for p,name in ((.62,"palm-turn"),(1,"palm-present")):
        for view in VIEWS:
            art=(front if p==1 else None) if view=="front" else views[name][view]
            a,b=(np.diff(project(poses[p],view),axis=0) for poses in (before,after))
            for i,(u,v) in enumerate(zip(a,b)):
                original=art_vector(art,*MARKS[i:i+2]) if art else None
                row=(p,view,NAMES[i],round(u[0],3),round(v[0],3),round(original[0],3) if art else "",
                     angle(u),angle(v),angle(original) if art else "")
                rows.append(row)
                if view=="45" and i==1:
                    residuals.append([round(abs(t[0]-original[0]),3) for t in (u,v)])
    with (VERIFY/"palm-three-view-angles.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("present","view","section","before_horizontal_px","after_horizontal_px","art_horizontal_px",
                         "before_screen_deg","after_screen_deg","art_screen_deg"))
        writer.writerows(rows)
    if any(after_error>=before_error for before_error,after_error in residuals):
        raise ValueError(f"Oblique forearm did not get closer: {residuals}")
    return residuals


def view_sheets(views,before,after):
    times=(30,33,37,48,65,68,72)
    front_art=json.loads((ART/"palm-front-landmarks.json").read_text(encoding="utf-8"))
    for view in VIEWS:
        sheet=Image.new("RGB",(224*len(times),440),"#f6f4f7")
        for i,n in enumerate(times):
            p=motion_value(n/24)
            name="palm-present" if p>=.86 else "palm-turn"
            if view=="front":
                im=Image.open(ART/front_art["image"]).convert("RGB").resize(front_art["sample"])
                art=front_art
                factor=scale(art)
                shoulder=np.array(art["shoulder"])
                box=(0,112,166,300)
                if name=="palm-turn":
                    # The front source depicts the hold. Use a neutral backdrop
                    # for the earlier projected pose rather than overlaying it.
                    im=Image.new("RGB",im.size,"#faf8fa")
            else:
                data=views[name]
                art=data[view]
                im=Image.open(ART/f"{name}.png").convert("RGB").resize(data["sample"])
                shoulder=np.array(art["shoulder"])
                factor=scale(art)
                box=(int(shoulder[0]-43),int(shoulder[1]-22),int(shoulder[0]+157),int(shoulder[1]+143))
            pane=im.crop(box)
            pane.thumbnail((211,192),Image.Resampling.LANCZOS)
            ratio=pane.width/(box[2]-box[0])
            for j,(title,poses,color) in enumerate((("BEFORE",before,"#925681"),("AFTER",after,"#007569"))):
                left=i*224
                top=j*220
                sheet.paste(pane,(left,top+20))
                draw=ImageDraw.Draw(sheet)
                draw.text((left+5,top+3),f"{title} {n/24:.3f}s  /  {view.upper()}",fill="#362b39")
                points=(project(interpolate(poses,p),view)/factor+shoulder-box[:2])*ratio+[left,top+20]
                draw.line([tuple(v) for v in points],fill=color,width=2)
                for x,y in points:
                    draw.ellipse((x-2,y-2,x+2,y+2),fill=color)
                x,y=points[2]
                draw.ellipse((x-5,y-5,x+5,y+5),outline=color,width=2)
        sheet.save(VERIFY/f"palm-view-fit-{view}.jpg",quality=95,subsampling=0)


def review(before_frames,after_frames,before_bones,out):
    for path in ("runtime/palm-presentation.motion3.json","runtime/full-body-acceptance.motion3.json",
                 "source/projection.csv","verification/bone-projection-frames.csv"):
        previous=subprocess.check_output(["git","show",f"{BASE}:{REL}/{path}"],cwd=ROOT)
        if previous!=(ROOT/path).read_bytes():
            raise ValueError(f"An unchanged file differs: {path}")
    before=read_poses(before_bones,"present","joint")
    after=read_poses(VERIFY/"palm-motion-bones-3d.csv","present","joint")
    error=validate_csv(np.array([[after[p][n] for n in ARM] for p in PALM_KEYS])[:,:,:2])
    model=skeleton()
    nodes=json.loads((VERIFY/"recalibrated-skeleton.json").read_text(encoding="utf-8"))["joints"]
    links=[(r["parent"],r["id"]) for r in nodes if r["parent"] in after[0] and r["id"] in after[0]]
    length_error=max(abs(np.linalg.norm(p[b]-p[a])-np.linalg.norm(model[b]-model[a]))
                     for p in after.values() for a,b in links)
    if length_error>2e-5:
        raise ValueError(f"Bone length changed by {length_error}")
    d=json.loads((ART/"landmarks.json").read_text(encoding="utf-8"))
    residuals=measure(d,before,after)
    view_sheets(d,before,after)
    idle=count_difference(frame(after_frames,0),frame(after_frames,108))
    soles=max(count_difference(frame(before_frames,n),frame(after_frames,n),920) for n in range(109))
    thigh=max(count_difference(frame(before_frames,n),frame(after_frames,n),560) for n in range(109))
    if idle or soles or thigh:
        raise ValueError(f"Idle/sole/lower body regression: {idle}/{soles}/{thigh}")
    (VERIFY/"palm-view-fit-results.json").write_text(json.dumps(dict(baseline=BASE,fps=24,
        frames=109,idle_rgb_difference=idle,max_sole_rgb_difference=soles,max_lower_body_rgb_difference=thigh,
        wrist_cuff_and_palm_key_error_px=error,max_bone_length_error_px=length_error,
        oblique_horizontal_residual_px=residuals),indent=2)+"\n",encoding="utf-8",newline="\n")
    numbers=(0,25,30,33,37,48,65,68,72,108)
    panel([[(f"{name} {n/24:.3f}s",frame(path,n)) for n in numbers]
           for name,path in (("BEFORE",before_frames),("AFTER",after_frames))],
          "palm-view-fit-full.jpg",scale=.26)
    panel([[(f"{name} {n/24:.3f}s",frame(path,n)) for n in (29,33,36,48,65,68,72)]
           for name,path in (("BEFORE",before_frames),("AFTER",after_frames))],
          "palm-view-fit-cuff.jpg",box=(15,194,215,455),scale=.88)
    out.mkdir(parents=True,exist_ok=True)
    for n in range(109):
        image=Image.new("RGB",(1024,1048),"#f6f4f7")
        draw=ImageDraw.Draw(image)
        for i,(title,path) in enumerate((("BEFORE",before_frames),("AFTER",after_frames))):
            image.paste(frame(path,n),(512*i,24))
            draw.text((512*i+10,5),f"{title}  {n/24:.3f}s  /  {n:03d}",fill="#302835")
        image.save(out/f"frame-{n:04}.png")


if __name__=="__main__":
    review(*map(Path,sys.argv[1:]))
