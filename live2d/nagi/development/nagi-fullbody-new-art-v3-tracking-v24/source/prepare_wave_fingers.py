"""Match the fingers to wave-03 while keeping the lower palm and wrist anchored."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.with_name(ROOT.name.removesuffix("24")+"18")/"source"))
from package_production import inputs

SIZE=(640,646)
SCALE=.9375
X,Y=np.meshgrid(np.arange(SIZE[0],dtype="float32"),np.arange(SIZE[1],dtype="float32"))
SX,SY=X*SCALE+20,Y*SCALE


def smooth(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)


def premultiplied(image):
    rgba=np.array(image,dtype="float32")/255
    rgba[:,:,:3] *= rgba[:,:,3:]
    return rgba


TIP_TARGETS=np.array([
    [182.1,196],[193.4,179.9],[205.9,172.3],[222.3,174.8],[246,207],
    [197.5,209.3],[205.2,203.7],[214,202.4],[225.4,214.5],
],dtype="float32")
OLD_TIPS=np.array([
    [181,202.1],[190,185.1],[200.2,175.9],[215.5,176],[241.1,204],
    [196.6,213.1],[203.3,206.3],[210.9,202.7],[223.5,213.6],
],dtype="float32")


def deform_fingers(rgba,strength,offset,limit):
    # Move one connected image at the in-betweens. Blending alpha from
    # differently fanned hands would leave a visible second set of lines.
    delta=OLD_TIPS-TIP_TARGETS
    xmap=np.zeros_like(X)
    ymap=np.zeros_like(Y)
    total=np.zeros_like(X)
    for (x,y),(dx,dy) in zip(TIP_TARGETS,delta,strict=True):
        distance=((SX-x-offset[0])**2+(SY-y-offset[1])**2)/158
        weight=np.exp(-distance)
        xmap+=dx*weight
        ymap+=dy*weight
        total+=weight
    factor=strength*limit/(SCALE*np.maximum(total,.45))
    return cv2.remap(rgba,X+xmap*factor,Y+ymap*factor,cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT)


def align(image,donor,strength,offset,settled):
    # Stop at the lower palm and fade before the adjacent hair. Work in
    # premultiplied color so that the finger gaps remain transparent.
    fingers=smooth((SY-145)/18)*smooth((239-SY)/17)*smooth((252-SX)/9)
    fingers*=smooth((SX-(163+offset[0]))/8)
    cuff=smooth((SY-251)/5)*smooth((269-SY)/10)*smooth((209-SX)/5)
    rgba=premultiplied(image)
    if settled:
        coverage=np.maximum(fingers,.7*cuff)[:,:,None]
        rgba+=(donor-rgba)*coverage
    else:
        rgba=deform_fingers(rgba,strength,offset,fingers)
    np.divide(rgba[:,:,:3],rgba[:,:,3:],out=rgba[:,:,:3],where=rgba[:,:,3:]>0)
    return Image.fromarray(np.rint(np.clip(rgba,0,1)*255).astype("uint8"),"RGBA")


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v23","tracking-v24")
                    .replace("追従 v23","追従 v24"),encoding="utf8")
    layout=work/"sprites.csv"
    with layout.open(newline="",encoding="ascii") as stream:
        rows=list(csv.reader(stream))
    with Image.open(ROOT.parent/"nagi-fullbody-new-art-v3/art/wave-03.png") as art:
        source=premultiplied(art.convert("RGBA").crop((0,0,*SIZE)))
    changed=[]
    # The nearest cels share the same fanned-finger posture. Keep the
    # artwork away from the earlier palm turn and the start of the return.
    for row in rows:
        name,x,y,_,*poses=row
        if not name.startswith("WaveJoined19_"):
            continue
        pose=int(poses[0])
        strength=float(smooth((pose-39)/3)*smooth((46-pose)/3))
        if strength==0:
            continue
        offset={40:(-7,4),41:(-2,2),42:(0,0),43:(-1,0),44:(-4,-1),45:(-10,-1)}[pose]
        donor=cv2.remap(source,X-offset[0]/SCALE,Y-offset[1]/SCALE,cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT)
        canvas=Image.new("RGBA",SIZE)
        with Image.open(base/f"{name}.png") as src:
            left,top=int(x),int(y)
            box=(left,top,left+src.width,top+src.height)
            canvas.paste(src.convert("RGBA"),(left,top))
        result=align(canvas,donor,strength,offset,pose in (42,43))
        drawn=result.getbbox()
        if any(drawn[i]<box[i] for i in (0,1)) or any(drawn[i]>box[i] for i in (2,3)):
            raise ValueError(f"Cropped source would lose pixels in pose {pose}")
        result.crop(box).save(work/f"{name}.png",optimize=True)
        changed.append(pose)
    if changed!=list(range(40,46)):
        raise ValueError(f"Unexpected wave poses: {changed}")
    with layout.open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.base,args.work)
