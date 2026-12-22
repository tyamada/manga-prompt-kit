"""Check the calibrated poses and compare their projections with the two drawings."""
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from palm_gesture import skeleton
from register_motion_views import ART, ROOT, VERIFY, scale
from review_bow_seam import frame
from review_bow_upper import count_difference, panel

REL="live2d/sumire/development/3d-bone-v2"
BASE="1f084200"


def read_poses(path,key,bone):
    result={}
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            result.setdefault(float(r[key]),{})[r[bone]]=np.array(
                [float(r["screen_x"]),float(r["screen_y"]),float(r.get("depth_toward_camera_px",r.get("z")))])
    return result


def positions(views, selected):
    image=Image.new("RGB",(1274,661),"#f6f4f7")
    labels=ImageDraw.Draw(image)
    for i,(name,joints,link,anchor) in enumerate(selected):
        labels.text((i*182+4,2),name.upper(),fill="#302538")
        for j,view in enumerate(("side","45")):
            info=views[name][view]
            art=Image.open(ART/f"{name}-{view}.jpg").convert("RGB")
            g=ImageDraw.Draw(art)
            s=min(scale(info),960/(info["floor"][1]-18))
            root=np.array([384,990])+s*(np.array(info[anchor])-info["floor"])
            base=joints[link[0]]
            points={}
            for joint in link:
                x,y,z=joints[joint]-base
                across=info["forward"]*z
                if view=="45":
                    across=(x+across)/math.sqrt(2)
                points[joint]=tuple(root+[across,y])
            g.line(list(points.values()),fill="#06746b",width=5)
            for x,y in points.values():
                g.ellipse((x-5,y-5,x+5,y+5),fill="#06746b")
            image.paste(art.resize((182,321),Image.Resampling.LANCZOS),(i*182,15+j*324))
    image.save(VERIFY/"motion-view-bone-projections.jpg",quality=94,subsampling=0)


def check(body_before,body_after,palm_before,palm_after):
    for name in ("full-body-acceptance.motion3.json","palm-presentation.motion3.json"):
        old=subprocess.check_output(["git","show",f"{BASE}:{REL}/runtime/{name}"],cwd=ROOT)
        if old!=(ROOT/"runtime"/name).read_bytes():
            raise ValueError("Unexpected change to motion curves")
    for before,after,length in ((body_before,body_after,205),(palm_before,palm_after,109)):
        first=frame(after,0)
        if count_difference(first,frame(after,length-1)):
            raise ValueError("Model did not return to idle")
        if any(count_difference(frame(before,n),frame(after,n),920) for n in range(length)):
            raise ValueError("Sole region changed")
    body=read_poses(VERIFY/"bone-projection-frames.csv","frame","joint")
    palm=read_poses(VERIFY/"palm-motion-bones-3d.csv","present","joint")
    neutral=palm[0]
    model=skeleton()
    parents=json.loads((VERIFY/"recalibrated-skeleton.json").read_text(encoding="utf-8"))["joints"]
    links=[(r["parent"],r["id"]) for r in parents if r["parent"] in neutral and r["id"] in neutral]
    error=max(abs(np.linalg.norm(points[b]-points[a])-np.linalg.norm(model[b]-model[a]))
              for points in palm.values() for a,b in links)
    if error>.00002:
        raise ValueError(f"Palm bone length changed by {error}")
    views=json.loads((ART/"landmarks.json").read_text(encoding="utf-8"))
    hand=("shoulderR","elbowR","wristR","palmR","MiddleTipR")
    trunk=("ankleR","kneeR","pelvis","neck")
    selected=[("palm-turn",palm[.62],hand,"shoulder"),("palm-present",palm[1],hand,"shoulder"),
              ("bow-entry",body[133],trunk,"ankle"),("bow-deep",body[148],trunk,"ankle"),
              ("bow-rise",body[176],trunk,"ankle"),("shift-screen-left",body[30],trunk,"ankle"),
              ("shift-screen-right",body[81],trunk,"ankle")]
    positions(views,selected)
    choices=[(body_before,body_after,n) for n in (30,81,133,148,176,204)]
    choices += [(palm_before,palm_after,n) for n in (33,48,108)]
    panel([[(f"{title} {n/24:.3f}s",frame((before,after)[j],n)) for before,after,n in choices]
           for j,title in enumerate(("BEFORE","AFTER"))],"motion-view-core-before-after.jpg",scale=.28)
    peak=palm[1]
    result=dict(
        baseline=BASE,frames_body=205,frames_palm=109,screen_lower_region_y_start=920,
        max_sole_raster_difference=0,final_idle_rgb_difference=0,
        palm_max_bone_length_error_px=error,
        palm_hold_z_increments_px=[round(float(peak[b][2]-peak[a][2]),4) for a,b in zip(hand,hand[1:])],
        shift_hold_pelvis_z_px=[float(body[n]["pelvis"][2]) for n in (30,81)],
    )
    (VERIFY/"motion-view-results.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
