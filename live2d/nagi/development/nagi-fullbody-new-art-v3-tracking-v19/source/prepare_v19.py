"""Rebuild the wave cel across the sleeve join and clean its faint outer rim."""
import argparse
import csv
import json
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT.with_name(ROOT.name.removesuffix("19")+"18")
sys.path.insert(0,str(OLD/"source"))
from package_production import inputs

W,H=640,646
Y,X=np.indices((H,W),dtype=np.float32)
JOIN_Y=357


def ease(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)


def source_cel(rows,work,pose):
    found=[r for r in rows if r[3]==100 and r[2]<H and pose in r[4]]
    if len(found)!=2 or max(r[2] for r in found)!=JOIN_Y:
        raise ValueError(f"Expected exactly two touching sleeve/torso bands at cel {pose}")
    img=Image.new("RGBA",(W,H))
    for name,x,y,_,_ in found:
        with Image.open(work/f"{name}.png") as layer:
            img.alpha_composite(layer.convert("RGBA"),(x,y))
    return np.array(img),[r[0] for r in found]


def bilinear(image,x,y):
    return cv2.remap(image,x.astype("float32"),y.astype("float32"),cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT)


def clean_upper_rim(image,joints,pose):
    e,w=np.asarray(joints,dtype=np.float32)
    axis=w-e
    length=np.linalg.norm(axis)
    u=axis/length
    n=np.array([-u[1],u[0]],dtype=np.float32)
    # Locate the upper cloth edge in each cross section of the forearm.
    ts=np.linspace(.11,.87,61,dtype="float32")
    ds=np.arange(0,36,.5,dtype="float32")
    q=e[None,None,:]+ts[:,None,None]*axis+ds[None,:,None]*n
    values=bilinear(image,q[...,0],q[...,1])
    # Stop at the first substantial alpha gap, before the hair or loose marks.
    void=values[...,3]<120
    valid=void.any(axis=1)
    edge=np.where(valid,ds[np.argmax(void,axis=1)],28)
    edge=cv2.medianBlur(edge.astype("float32").reshape(-1,1),3).ravel()
    edge=np.clip(edge,13,33)
    edge=cv2.GaussianBlur(edge.reshape(-1,1),(1,7),1.25).ravel()
    t=((X-e[0])*u[0]+(Y-e[1])*u[1])/length
    side=(X-e[0])*n[0]+(Y-e[1])*n[1]
    boundary=np.interp(t,ts,edge).astype("float32")
    d=boundary-side
    # Continue neighboring cloth into the patch, retaining one narrow shadow
    # at the outside edge. The cuff, hand, lower seam and skin stay in place.
    pen=(np.minimum(side,boundary-10)-side).astype("float32")
    donor=bilinear(image,X+pen*n[0],Y+pen*n[1])[...,:3].astype("float32")
    ink=np.array([121.,112.,140.],dtype=np.float32)
    outline=.71*(1-ease((d-.65)/2.9))
    proposed=donor+(ink-donor)*outline[...,None]
    in_cel=ease((pose-28)/3)*ease((41-pose)/4)
    along=ease((t-.13)/.14)*ease((.86-t)/.10)
    r,g,b=image[...,:3].astype("float32").transpose(2,0,1)
    cloth=ease((b-r-3)/13)*ease((r-97)/43)*ease((image[...,3]-18)/97)
    region=in_cel*along*ease((d+.06)/.92)*ease((boundary-side+0.4)/1.1)
    region*=ease((15-d)/5)*cloth
    canvas=image.copy()
    canvas[...,:3]=np.uint8(np.rint(np.clip(image[...,:3]+
                              (proposed-image[...,:3])*region[...,None],0,255)))
    return canvas,int(np.any(canvas!=image,axis=2).sum())


def wave_poses(path):
    segments=json.loads(path.read_text(encoding="utf8"))["Curves"][0]["Segments"]
    values={int(segments[1])}
    k=2
    while k<len(segments):
        k+=7 if segments[k]==1 else 3
        value=segments[k-1]
        if int(value)!=value:
            raise ValueError("The wave exposure keys must be integral.")
        values.add(int(value))
    values.remove(0)
    return values


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    code=(work/"TrackingModel.java").read_text(encoding="utf8")
    (work/"TrackingModel.java").write_text(code.replace("tracking-v18","tracking-v19")
        .replace("追従 v18","追従 v19"),encoding="utf8")
    src=(work/"sprites.csv").read_text(encoding="ascii").splitlines()
    data=[(r[0],*map(int,r[1:4]),set(map(int,r[4:]))) for r in map(lambda x:x.split(","),src)]
    selected=wave_poses(OLD/"runtime/motions/wave.motion3.json")
    guides=json.loads((ROOT/"source/wave-forearm-guide.json").read_text(encoding="utf8"))
    output=[]
    for name,x,y,order,ids in data:
        poses=ids-selected if order==100 and y<H else ids
        if poses:
            output.append((name,x,y,order,*sorted(poses)))
    audit={}
    for pose in sorted(selected):
        source,layer_ids=source_cel(data,base,pose)
        guide=guides["elbow_wrist"][str(pose)] if str(pose) in guides["elbow_wrist"] else None
        if guide:
            changed,pixels=clean_upper_rim(source,guide,pose)
        else:
            changed,pixels=source,0
        assert np.array_equal(source[...,3],changed[...,3])
        img=Image.fromarray(changed)
        box=img.getbbox()
        name=f"WaveJoined19_{pose:03d}"
        img.crop(box).save(work/f"{name}.png",optimize=True)
        output.append((name,*box[:2],100,pose))
        audit[str(pose)]={"previous_bands":layer_ids,"rgb_corrected_pixels":pixels}
    with (work/"sprites.csv").open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(output)
    (work/"wave-v19-preparation.json").write_text(json.dumps({"join_y_removed":JOIN_Y,
       "joined_cels":len(selected),"details":audit},ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("v18",type=Path)
    p.add_argument("work",type=Path)
    a=p.parse_args()
    main(a.v18,a.work)
