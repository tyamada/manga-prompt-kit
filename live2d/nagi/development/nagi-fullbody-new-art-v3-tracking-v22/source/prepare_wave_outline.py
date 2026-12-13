"""Align the greeting sleeve and loose back-hair contour to wave-03."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.with_name(ROOT.name.removesuffix("22")+"18")/"source"))
from package_production import inputs

SIZE = (640,646)
SCALE = .9375
X,Y = np.meshgrid(np.arange(SIZE[0],dtype="float32"),np.arange(SIZE[1],dtype="float32"))
SX,SY = X*SCALE+20,Y*SCALE
# Horizontal deviations measured in the 640×960 comparison at frame 46.
# Limit this repair to the cuff's lower seam, elbow, and exposed hair below it.
ROWS = (254,264,280,294,306,322,331,340,346,352,361,375,390,401,405,413,425,442)
OFFSETS = (0,-.7,-3.8,-.5,0,-.8,1.8,8.5,12,10,5,3.5,5,6.7,7.8,1,3,0)


def smooth(value):
    t = np.clip(value,0,1)
    return t*t*(3-2*t)


def align(image, amount):
    # Displace the exposed edge, tapering smoothly toward the garment and body.
    row_offset = np.interp(SY[:,0],ROWS,OFFSETS).astype("float32")
    row_offset = cv2.GaussianBlur(row_offset[:,None],(1,13),2.25)[:,0,None]
    lateral = smooth((267-SX)/44)
    dx = row_offset*lateral*amount/SCALE
    pixels = np.array(image,dtype="float32")/255
    pixels[:,:,:3] *= pixels[:,:,3:]
    output = cv2.remap(pixels,X-dx,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    np.divide(output[:,:,:3],output[:,:,3:],out=output[:,:,:3],where=output[:,:,3:]>0)
    return Image.fromarray(np.rint(np.clip(output,0,1)*255).astype("uint8"),"RGBA")


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v21","tracking-v22")
                    .replace("追従 v21","追従 v22"),encoding="utf8")
    layout=work/"sprites.csv"
    with layout.open(newline="",encoding="ascii") as source:
        rows=list(csv.reader(source))
    changed=[]
    for row in rows:
        name,x,y,_,*poses=row
        if not name.startswith("WaveJoined19_"):
            continue
        pose=int(poses[0])
        amount=float(smooth((pose-38)/4)*smooth((48-pose)/4))
        if amount == 0:
            continue
        canvas=Image.new("RGBA",SIZE)
        with Image.open(base/f"{name}.png") as src:
            canvas.paste(src.convert("RGBA"),(int(x),int(y)))
        out=align(canvas,amount)
        bounds=out.getbbox()
        out.crop(bounds).save(work/f"{name}.png",optimize=True)
        row[1:3]=map(str,bounds[:2])
        changed.append(pose)
    if changed != list(range(39,48)):
        raise ValueError(f"Unexpected wave poses selected: {changed}")
    with layout.open("w",newline="",encoding="ascii") as output:
        csv.writer(output).writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.base,args.work)
