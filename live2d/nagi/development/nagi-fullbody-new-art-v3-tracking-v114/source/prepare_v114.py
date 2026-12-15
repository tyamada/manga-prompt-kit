"""Extend the v113 art corrections through the adjoining motion and yaw keys."""
from pathlib import Path
import argparse
import csv
import json
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v113/source"))
from prepare_v113 import BODY, FACES, FACE_PARTS, EXPRESSIONS, adjust_sprite, exact_replace, transfer


def smoother(value):
    t=float(np.clip(value,0,1))
    return t*t*t*(t*(t*6-15)+10)


def rgba_support(folder, parts):
    canvas=np.zeros((960,640),np.float32)
    for name,spec in parts.items():
        x,y=spec["xy"]
        with Image.open(folder/f"{name}.png") as image:
            alpha=np.asarray(image.convert("RGBA"))[...,3].astype(np.float32)/255
        w,h=spec["size"]
        area=canvas[y:y+h,x:x+w]
        np.maximum(area,alpha,out=area)
    return canvas


def prepare(base,working,report_path):
    cv2.setNumThreads(2)
    working.mkdir(parents=True,exist_ok=True)
    for path in base.iterdir():
        if path.is_file() and path.suffix in (".png",".csv",".java") and not path.name.startswith("texture_"):
            copyfile(path,working/path.name)
    fit=DEV/"nagi-fullbody-new-art-v3-tracking-v113/art-fit"
    metadata=json.loads((fit/"alignment.json").read_text(encoding="utf-8"))["keys"]
    raw=np.memmap(base/"compare/v113-comparison.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    parameters=np.loadtxt(base/"compare/v113-comparison.csv",delimiter=",")
    sprites=list(csv.reader((base/"sprites.csv").open(encoding="utf-8")))
    angles=list(csv.reader((base/"turn-plates.csv").open(encoding="utf-8")))
    # Calculate all target deltas first, so nearby poses share one normalized
    # correction rather than acquiring two visually stacked contours.
    pending={}
    verification={}
    for key,(motion,frame,prefix,boxes) in BODY.items():
        spec=metadata[key]
        slot=spec["baseline_frame"]
        with Image.open(fit/"registered"/f"{key}.png") as img:
            ref=np.asarray(img.convert("RGB"))
        weightmap=rgba_support(fit/"parts"/key,spec["parts"])
        shift,shade=transfer(raw[slot],ref,weightmap,boxes.values())
        span=10 if motion in ("wave","shift") else 8
        center=round(parameters[slot,0])
        applied=0
        for name,x,y,order,*ids in sprites:
            if order!="100" or not name.startswith(prefix) or len(ids)!=1 or (prefix=="Body" and int(y)>=620):
                continue
            offset=abs(int(ids[0])-center)
            if offset>=span:
                continue
            weight=smoother(1-offset/span)*.78
            if weight<.007:
                continue
            pending.setdefault((name+".png",int(x),int(y),prefix=="Body"),[]).append((shift,shade,weight))
            applied+=1
        verification[key]={"motion":motion,"frame":frame,"center_selector":center,
                           "max_neighbor_selectors":span-1,"cels":applied}
    for key,(motion,frame) in FACES.items():
        spec=metadata[key]
        slot=spec["baseline_frame"] if motion=="turncheck" else 448+len(EXPRESSIONS)+(frame>0)
        with Image.open(fit/"registered"/f"{key}.png") as img:
            ref=np.asarray(img.convert("RGB"))
        # The eye and mouth ink remain on independently tracked meshes.
        parts={k:v for k,v in spec["parts"].items() if k!="collar"}
        weightmap=rgba_support(fit/"parts"/key,parts)
        weightmap[99:185,258:390]=0
        boxes=[FACE_PARTS[k] for k in parts]
        shift,shade=transfer(raw[slot],ref,weightmap,boxes)
        center=parameters[slot,1]
        applied=0
        for identifier,angle in angles:
            angle=float(angle)
            weight=smoother(1-abs(angle-center)/4.5)*.48*smoother(abs(angle)/6)
            if weight<.006:
                continue
            for layer in ("TurnHead","TurnFringe"):
                target=(f"{layer}{identifier}.png",(207-20)/.9375,39/.9375,False)
                pending.setdefault(target,[]).append((shift,shade,weight))
                applied+=1
        verification[key]={"motion":motion,"frame_or_angle":frame,"center_angle":float(center),
                           "support_deg":4.5,"cels":applied}
    for (name,x,y,split),changes in pending.items():
        amount=sum(item[2] for item in changes)
        divisor=max(1.0,amount)
        flow=sum(item[0]*(item[2]/divisor) for item in changes)
        shade=sum(item[1]*(item[2]/divisor) for item in changes)
        adjust_sprite(working/name,x,y,flow,shade,1,split)
    source=working/"TrackingModel.java"
    text=source.read_text(encoding="utf-8").replace("tracking-v113","tracking-v114").replace("追従 v113","追従 v114")
    # Use the closed-eye shape only near the fully closed key. Open/half-open
    # tracking keeps its own mesh and is not pulled into the target pose.
    text=exact_replace(text,"(3.7f+1.1f*curved)*(1-fade(openNow/.18f))",
                      "(4.15f+1.45f*curved)*(1-fade(openNow/.15f))")
    source.write_text(text,encoding="utf-8")
    report_path.write_text(json.dumps({"art_keys":verification,"changed_cels":len(pending)},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("base","working","report_path"):
        parser.add_argument(field,type=Path)
    prepare(**vars(parser.parse_args()))
