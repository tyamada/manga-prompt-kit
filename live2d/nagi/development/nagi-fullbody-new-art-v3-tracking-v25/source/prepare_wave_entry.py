"""Match the early wave arm reach to the approved wave-01 posture."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.with_name(ROOT.name.removesuffix("25")+"18")/"source"))
from package_production import inputs

SIZE=(640,646)
SCALE=.9375
X,Y=np.meshgrid(np.arange(SIZE[0],dtype="float32"),np.arange(SIZE[1],dtype="float32"))
SX,SY=X*SCALE+20,Y*SCALE
ROWS=(273,319,351,374,393,413,438,461,486,530,562,597)
X_SHIFT=(0,0,1,0,-2,-2,0,4,6,5,2,0)
Y_SHIFT=(0,-3,-7,-10,-13,-17,-24,-29,-33,-34,-22,0)


def smooth(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)


def align(cel,phase):
    # A single continuous field carries the cuff, hand and sleeve together.
    # Keep the adjacent waist/skirt and upper body outside the deformation.
    arm_end=269-33*smooth((SY-365)/120)
    arm=smooth((arm_end-SX)/23)
    x=np.interp(SY[:,0],ROWS,X_SHIFT).astype("float32")
    y=np.interp(SY[:,0],ROWS,Y_SHIFT).astype("float32")
    x=cv2.GaussianBlur(x[:,None],(1,13),2.4)[:,0,None]
    y=cv2.GaussianBlur(y[:,None],(1,13),2.4)[:,0,None]
    # As the hand moves away from the body after the first key, keep the
    # vertical correction continuous and gradually release to the old path.
    scale=phase*arm/SCALE
    rgba=np.array(cel,dtype="float32")/255
    rgba[:,:,:3]*=rgba[:,:,3:]
    updated=cv2.remap(rgba,X-x*scale,Y-y*scale,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    np.divide(updated[:,:,:3],updated[:,:,3:],out=updated[:,:,:3],where=updated[:,:,3:]>0)
    return Image.fromarray(np.rint(np.clip(updated,0,1)*255).astype("uint8"),"RGBA")


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v24","tracking-v25")
                    .replace("追従 v24","追従 v25"),encoding="utf8")
    layout=work/"sprites.csv"
    with layout.open(newline="",encoding="ascii") as stream:
        rows=list(csv.reader(stream))
    changed=[]
    for row in rows:
        name,x,y,_,*poses=row
        if not name.startswith("WaveJoined19_"):
            continue
        pose=int(poses[0])
        phase=float(smooth(pose/4)*smooth((18-pose)/13))
        if phase==0:
            continue
        canvas=Image.new("RGBA",SIZE)
        with Image.open(base/f"{name}.png") as src:
            x0,y0=int(x),int(y)
            box=(x0,y0,x0+src.width,y0+src.height)
            canvas.paste(src.convert("RGBA"),(x0,y0))
        posed=align(canvas,phase)
        actual=posed.getbbox()
        box=(min(box[0],actual[0]),min(box[1],actual[1]),max(box[2],actual[2]),max(box[3],actual[3]))
        posed.crop(box).save(work/f"{name}.png",optimize=True)
        row[1:3]=map(str,box[:2])
        changed.append(pose)
    if changed!=list(range(1,18)):
        raise ValueError(f"Unexpected wave poses: {changed}")
    with layout.open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.base,args.work)
