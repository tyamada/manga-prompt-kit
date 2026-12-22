"""Inspect newly split textures and the rendered motion regression."""
import csv
import io
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from recut_bone_parts import PARTS, ROOT, VERIFY, canvas, screen
from review_bow_seam import frame
from review_bow_upper import count_difference, panel

BASE="5f45d4c6"
REL="live2d/sumire/development/3d-bone-v2"


def original(path):
    return subprocess.check_output(["git","show",f"{BASE}:{REL}/{path}"],cwd=ROOT)


def missing_interior(before,after):
    a=np.asarray(before)
    b=np.asarray(after)
    foreground=np.any(a!=a[0,0],axis=2).astype(np.uint8)
    interior=cv2.erode(foreground,np.ones((5,5),np.uint8)).astype(bool)
    missing=interior&np.all(b==b[0,0],axis=2)
    return int(missing.sum())


def verify(before_body,after_body,before_palm,after_palm):
    for filename in ("source/projection.csv","source/palm-projection.csv",
                     "runtime/full-body-acceptance.motion3.json","runtime/palm-presentation.motion3.json"):
        if original(filename)!=(ROOT/filename).read_bytes():
            raise ValueError(f"Unexpected deformation or motion difference: {filename}")
    old=Image.open(io.BytesIO(original("verification/parts-neutral.png"))).convert("RGBA")
    new=Image.open(VERIFY/"parts-neutral.png").convert("RGBA")
    a,b=(np.asarray(im) for im in (old,new))
    neutral_diff=int(np.count_nonzero(np.any(a!=b,axis=2)&((a[:,:,3]>0)|(b[:,:,3]>0))))
    results={"baseline":BASE,"neutral_art_pixel_difference":neutral_diff}
    for name,before,after,n in (("body",before_body,after_body,205),("palm",before_palm,after_palm,109)):
        initial=frame(after,0)
        rest=count_difference(initial,frame(after,n-1))
        sole=interior=0
        worst=0
        for i in range(n):
            c,d=(frame(r,i) for r in (before,after))
            sole=max(sole,count_difference(c,d,949))
            missing=missing_interior(c,d)
            if missing>interior:
                worst=i
                interior=missing
        results[name]=dict(frames=n,idle_return_pixels=rest,sole_region_difference=sole,
                           max_missing_interior_pixels=interior,max_missing_at_frame=worst)
        if neutral_diff or rest or sole or interior:
            raise ValueError(results)
    (VERIFY/"bone-recut-results.json").write_text(
        json.dumps(results,indent=2)+"\n",encoding="utf-8",newline="\n")


def cut_sheet():
    with (PARTS/"layers.csv").open() as f:
        parts={r[0]:r for r in csv.reader(f)}
    main=Image.open(VERIFY/"parts-neutral.png").convert("RGBA")
    board=Image.new("RGB",(1170,700),"#f6f3f6")
    labels=ImageDraw.Draw(board)
    inset=main.resize((320,640),Image.Resampling.LANCZOS)
    board.paste(inset,(0,36),inset)
    xoff,yoff=0,36
    groups=(("Shoulder + elbow",("SleeveR","ForearmSleeveR"),("shoulderR","elbowR","wristR"),(74,192,220,438)),
            ("Wrist + knuckle",("CuffR","HandR","DigitsHandR"),("wristR","palmR","MiddleMCPR"),(66,407,145,557)),
            ("Face + outer hair",("HairShellHeadFront","HeadFront","Neck","NeckBase"),("eyeR","eyeL","neck"),(146,0,366,223)),
            ("Chest + lumbar",("TorsoVest","WaistVest","Belt"),("chest","lumbar","pelvis"),(161,184,344,427)),
            ("Waist + skirt",("SkirtUnder","SkirtUnderL","SkirtPanel1","SkirtPanel3"),("pelvis","hipR","hipL"),(136,389,376,556)),
            ("Knee + ankle",("ThighR","KneeSkinR","ShinR","SockR","AnkleSockR","LoaferR"),("hipR","kneeR","ankleR"),(174,515,253,995)))
    labels_short={"ForearmSleeveR":"Forearm sleeve","HairShellHeadFront":"Outer hair","HeadFront":"Face + glasses",
                  "DigitsHandR":"Fingertips","SkirtUnderL":"Left lining"}
    for i,(title,names,bones,box) in enumerate(groups):
        x=324+(i%3)*280
        y=(i//3)*345
        labels.text((x+10,y+8),title,fill="#312a36")
        for k,name in enumerate(names):
            im=canvas(parts[name]).crop(box)
            im.thumbnail((85,220),Image.Resampling.LANCZOS)
            bx=x+(k%3)*91
            by=y+26+(k//3)*152
            im.thumbnail((85,129),Image.Resampling.LANCZOS)
            board.paste(im,(bx+(85-im.width)//2,by),im)
            labels.text((bx+3,by+130),labels_short.get(name,name),fill="#312a36")
        for bone in bones:
            bx,by=screen(bone)*.625+[xoff,yoff]
            labels.ellipse((bx-2.5,by-2.5,bx+2.5,by+2.5),fill="#0a776d")
    labels.text((12,12),"RECOMBINED  |  BIND JOINTS",fill="#312a36")
    board.save(VERIFY/"bone-recut-parts.jpg",quality=95,subsampling=0)


def sheets(before_body,after_body,before_palm,after_palm):
    keyframes=[(before_body,after_body,n) for n in (0,30,81,134,148,173,204)]
    keyframes.extend((before_palm,after_palm,n) for n in (33,48,68,108))
    panel([[(f"{title} {n/24:.3f}s",frame((a,b)[i],n)) for a,b,n in keyframes]
           for i,title in enumerate(("BEFORE","AFTER"))],"bone-recut-motion.jpg",scale=.23)
    for name,a,b,nums,box in (
        ("arm",before_palm,after_palm,(28,33,37,48,66,69,74),(15,194,217,467)),
        ("body",before_body,after_body,(30,81,133,148,172,204),(110,59,410,743))):
        panel([[(f"{title} {n/24:.3f}s",frame(path,n)) for n in nums]
               for title,path in (("BEFORE",a),("AFTER",b))],
              f"bone-recut-{name}.jpg",box=box,scale=.73 if name=="arm" else .48)


if __name__=="__main__":
    inputs=list(map(Path,sys.argv[1:]))
    verify(*inputs)
    cut_sheet()
    sheets(*inputs)
