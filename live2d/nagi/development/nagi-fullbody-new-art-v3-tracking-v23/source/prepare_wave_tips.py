"""Restore wave-03's narrow hair tips and the visible skirt edge at the raised pose."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.with_name(ROOT.name.removesuffix("23")+"18")/"source"))
from package_production import inputs

SIZE = (640,646)
SCALE = .9375
X,Y = np.meshgrid(np.arange(SIZE[0],dtype="float32"),np.arange(SIZE[1],dtype="float32"))
SX,SY = X*SCALE+20,Y*SCALE


def smooth(value):
    t = np.clip(value,0,1)
    return t*t*(3-2*t)


def premultiplied(image):
    result = np.array(image,dtype="float32")/255
    result[:,:,:3] *= result[:,:,3:]
    return result


def restore(image,donor,amount):
    original = premultiplied(image)
    # The approved art has one narrow outer tip and a single opening between
    # locks at this height. Use its alpha as well as its hair color.
    hair = smooth((SY-349)/17) * smooth((443-SY)/18) * smooth((266-SX)/19)
    hair *= smooth((SX-210)/10)*amount
    mixed = original+(donor-original)*hair[:,:,None]
    # Carry the waist-side skirt boundary toward the artwork without moving
    # its horizontal hemline, waistband or legs.
    skirt = smooth((SY-428)/26)*smooth((534-SY)/25)*smooth((274-SX)/41)
    dx = amount*5*skirt/SCALE
    result = cv2.remap(mixed,X-dx,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    np.divide(result[:,:,:3],result[:,:,3:],out=result[:,:,:3],where=result[:,:,3:]>0)
    return Image.fromarray(np.rint(np.clip(result,0,1)*255).astype("uint8"),"RGBA")


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v22","tracking-v23")
                    .replace("追従 v22","追従 v23"),encoding="utf8")
    layout=work/"sprites.csv"
    with layout.open(newline="",encoding="ascii") as stream:
        rows=list(csv.reader(stream))
    art=ROOT.parent/"nagi-fullbody-new-art-v3/art/wave-03.png"
    with Image.open(art) as image:
        donor=premultiplied(image.convert("RGBA").crop((0,0,*SIZE)))
    changed=[]
    for row in rows:
        name,x,y,_,*poses=row
        if not name.startswith("WaveJoined19_"):
            continue
        pose=int(poses[0])
        amount=float(smooth((pose-38)/4)*smooth((48-pose)/4))
        if amount==0:
            continue
        canvas=Image.new("RGBA",SIZE)
        with Image.open(base/f"{name}.png") as src:
            canvas.paste(src.convert("RGBA"),(int(x),int(y)))
        output=restore(canvas,donor,amount)
        box=output.getbbox()
        output.crop(box).save(work/f"{name}.png",optimize=True)
        row[1:3]=map(str,box[:2])
        changed.append(pose)
    if changed!=list(range(39,48)):
        raise ValueError(f"Unexpected wave poses: {changed}")
    with layout.open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.base,args.work)
