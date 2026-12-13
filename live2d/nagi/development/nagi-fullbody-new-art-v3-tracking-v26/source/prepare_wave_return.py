"""Bring the return through the illustrated wave-04 pose without layering two hands."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.with_name(ROOT.name.removesuffix("26")+"18")/"source"))
from package_production import inputs

SIZE=(640,646)
SCALE=.9375
X,Y=np.meshgrid(np.arange(SIZE[0],dtype="float32"),np.arange(SIZE[1],dtype="float32"))
SX,SY=X*SCALE+20,Y*SCALE
# Per-exposure screen offsets at the hand and elbow. The intermediate
# target is wave-04 at 1.70 seconds, between the approved key and return.
OFFSETS={
    43:(1,4,0,2),44:(5,14,1,5),45:(13,26,3,9),46:(28,34,5,13),
    47:(40,35,7,16),48:(43,27,7,14),49:(39,20,6,12),50:(30,15,5,9),
    51:(22,14,4,7),52:(13,10,2,5),53:(7,6,1,3),54:(3,3,0,1),
}


def smooth(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)


def align(cel, offsets):
    hand_x,hand_y,elbow_x,elbow_y=offsets
    # Carry the fingers and cuff as one region. Ease to the smaller
    # elbow displacement over the cloth, and to zero near the chest.
    mix=smooth((370-SY)/72)
    affected=smooth((288-SX)/55)*smooth((402-SY)/35)*smooth((SY-147)/42)
    dx=(hand_x*mix+elbow_x*(1-mix))*affected/SCALE
    dy=(hand_y*mix+elbow_y*(1-mix))*affected/SCALE
    rgba=np.array(cel,dtype="float32")/255
    rgba[:,:,:3]*=rgba[:,:,3:]
    out=cv2.remap(rgba,X-dx,Y-dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    np.divide(out[:,:,:3],out[:,:,3:],out=out[:,:,:3],where=out[:,:,3:]>0)
    return Image.fromarray(np.rint(np.clip(out,0,1)*255).astype("uint8"),"RGBA")


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v25","tracking-v26")
                    .replace("追従 v25","追従 v26"),encoding="utf8")
    layout=work/"sprites.csv"
    with layout.open(newline="",encoding="ascii") as stream:
        rows=list(csv.reader(stream))
    changed=[]
    for row in rows:
        name,x,y,_,*poses=row
        if not name.startswith("WaveJoined19_"):
            continue
        pose=int(poses[0])
        if pose not in OFFSETS:
            continue
        canvas=Image.new("RGBA",SIZE)
        with Image.open(base/f"{name}.png") as src:
            x0,y0=int(x),int(y)
            box=(x0,y0,x0+src.width,y0+src.height)
            canvas.paste(src.convert("RGBA"),(x0,y0))
        posed=align(canvas,OFFSETS[pose])
        actual=posed.getbbox()
        box=(min(box[0],actual[0]),min(box[1],actual[1]),max(box[2],actual[2]),max(box[3],actual[3]))
        posed.crop(box).save(work/f"{name}.png",optimize=True)
        row[1:3]=map(str,box[:2])
        changed.append(pose)
    if changed!=list(OFFSETS):
        raise ValueError(f"Unexpected wave poses: {changed}")
    with layout.open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.base,args.work)
