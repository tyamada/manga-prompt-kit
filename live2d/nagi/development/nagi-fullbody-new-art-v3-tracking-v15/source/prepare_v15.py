"""Correct the intermediate cheek and jaw against adjacent registered originals."""
import argparse
import json
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
DEVELOPMENT=ROOT.parent
V14=DEVELOPMENT/(ROOT.name.removesuffix("15")+"14")
V13=DEVELOPMENT/(ROOT.name.removesuffix("15")+"13")
sys.path[:0]=[str(V14/"source"),str(V13/"source")]
from compare_face_outline import BANDS, contour
from prepare_turn_art import BOX, get_art, smooth

X0,Y0,X1,Y1=BOX
YY,XX=np.indices((Y1-Y0,X1-X0),dtype="float32")
BG=np.array([244,245,248],dtype="float32")
CENTERS=(-9.75,9.75)
RADIUS=4.


def texture(path):
    return np.asarray(Image.open(path).convert("RGBA"),dtype="float32")/255


def frame(tile):
    rgb=tile[...,:3]*255*tile[...,3:4]+BG*(1-tile[...,3:4])
    out=np.broadcast_to(BG,(960,640,3)).astype("uint8").copy()
    out[Y0:Y1,X0:X1]=np.rint(rgb).astype("uint8")
    return out


def anatomy(raster):
    _, values=contour(raster)
    return np.array([values["bands_left_right"][str(y)] for y in BANDS],float),np.array(values["chin_xy"])


def references():
    source={angle:anatomy(raster) for angle,raster,_ in get_art()}
    targets={}
    for angle in CENTERS:
        lower=int(np.floor(angle/4))*4
        upper=lower+4
        mix=(angle-lower)/4
        targets[angle]=(tuple((1-mix)*x+mix*y for x,y in zip(source[lower],source[upper],strict=True)),
                         (lower,upper),mix)
    return targets


def profile(angle):
    distance=min(abs(angle-center) for center in CENTERS)
    if distance>=RADIUS:
        return 0.
    return float((1+np.cos(np.pi*distance/RADIUS))*.5)


def transform(tile, bands, chin, target, amount):
    cheeks,tip=target
    x,y=XX+X0,YY+Y0
    bottom=max(chin[1],181)
    rows=(153,*BANDS,bottom,200)
    edges=np.vstack((bands[0],bands,np.repeat(chin[0],2),np.repeat(chin[0],2)))
    shifts=np.vstack(((0.,0.),cheeks-bands,np.repeat(tip[0]-chin[0],2),(0.,0.)))
    left,right=(np.interp(y,rows,e) for e in edges.T)
    left_dx,right_dx=(np.interp(y,rows,s) for s in shifts.T)
    across=np.clip((x-left)/np.maximum(1,right-left),0,1)
    rim=smooth((x-left+13)/13)*smooth((right+13-x)/13)
    dx=(left_dx+(right_dx-left_dx)*across)*rim*amount
    # Move the tip below the cheeks. Blend back to the fixed upper neck above
    # the base of the collar; keep all eye, ear and clothing pixels in place.
    vertical=smooth((y-176)/max(4,bottom-176))*smooth((200-y)/(200-bottom))
    chin_width=smooth((20-np.abs(x-chin[0]))/13)
    dy=(tip[1]-chin[1])*vertical*chin_width*amount
    pm=tile.copy()
    pm[...,:3]*=pm[...,3:4]
    result=cv2.remap(pm,(XX-dx).astype("float32"),(YY-dy).astype("float32"),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    result[...,:3]/=np.maximum(result[...,3:4],1e-6)
    return np.clip(result,0,1)


def main(baseline,work):
    work.mkdir(parents=True,exist_ok=True)
    for f in baseline.glob("*.png"):
        if not f.name.startswith(("texture_","Turn")):
            copyfile(f,work/f.name)
    for name in ("sprites","placements","art-face-keys","ear-keys","head-landmarks",
                 "head-warp","uniform-keys","turn-features","turn-plates"):
        copyfile(baseline/(name+".csv"),work/(name+".csv"))
    source_java=(baseline/"TrackingModel.java").read_text(encoding="utf8")
    (work/"TrackingModel.java").write_text(source_java.replace("tracking-v14","tracking-v15")
        .replace("追従 v14","追従 v15"),encoding="utf8")

    target=references()
    data={}
    count=0
    for line in (work/"turn-plates.csv").read_text(encoding="ascii").splitlines():
        name,text=line.split(",")
        angle=float(text)
        weight=profile(angle)
        paths=[baseline/f"Turn{part}{name}.png" for part in ("Head","Fringe")]
        if not weight:
            for path in paths:
                copyfile(path,work/path.name)
            continue
        target_angle=min(CENTERS,key=lambda center:abs(angle-center))
        marks,originals,mix=target[target_angle]
        head=texture(paths[0])
        bands,chin=anatomy(frame(head))
        # Use the correction measured at the target angle, rather than aiming
        # neighboring frames at one fixed outline. The jaw can continue turning.
        center_name=f"{round((target_angle+16)*4):03}"
        reference_head=texture(baseline/f"TurnHead{center_name}.png")
        ref_bands,ref_chin=anatomy(frame(reference_head))
        goal=(bands+marks[0]-ref_bands,chin+marks[1]-ref_chin)
        for path,tile in zip(paths,(head,texture(paths[1])),strict=True):
            changed=transform(tile,bands,chin,goal,weight)
            result=np.uint8(np.rint(changed*255))
            Image.fromarray(result).save(work/path.name,optimize=True)
        count+=1
        if angle in CENTERS:
            out_bands,out_chin=anatomy(frame(texture(work/paths[0].name)))
            data[str(angle)]={"originals":originals,"weight_second_original":mix,
                "reference_bands":marks[0].tolist(),"reference_chin":marks[1].tolist(),
                "v14_bands":bands.tolist(),"v14_chin":chin.tolist(),
                "v15_texture_bands":out_bands.tolist(),"v15_texture_chin":out_chin.tolist()}
    info={"angle_center_degrees":CENTERS,"falloff_radius_degrees":RADIUS,
          "adjusted_texture_angles":count,"rows":BANDS,"targets":data}
    (work/"outline-targets.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",
                                             encoding="utf8")
    print(json.dumps(info,ensure_ascii=False))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("v14",type=Path)
    p.add_argument("work",type=Path)
    args=p.parse_args()
    main(args.v14,args.work)
