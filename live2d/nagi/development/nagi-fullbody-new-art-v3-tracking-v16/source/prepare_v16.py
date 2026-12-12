"""Round the cheek edge and paint a single neck joining the fixed collar."""
import argparse
import json
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
V15=ROOT.with_name(ROOT.name.removesuffix("16")+"15")
sys.path.insert(0,str(V15/"source"))
from prepare_v15 import BOX, XX, YY, frame, texture, smooth, contour

OX,OY,_,_=BOX
X,Y=XX+OX,YY+OY
CHEEK_CENTER=11.75
CHEEK_RADIUS=4.25


def make_head_warp(tile, angle, jaw):
    absolute=abs(angle)
    weight=smooth(1-abs(absolute-CHEEK_CENTER)/CHEEK_RADIUS)
    sign=1 if angle>0 else -1
    # Use the visible skin edge where it passes the cheek, away from the eye,
    # the temple and the chin. A single rounded bulge replaces the straight run.
    points=[]
    for y in (151,155,160,165,170,175,180):
        xs=jaw[jaw[:,1]==y,0]
        if xs.size:
            points.append((y,max(xs) if sign>0 else min(xs)))
    if len(points)<2 or weight==0:
        return tile.copy()
    edge=np.interp(Y,*np.asarray(points).T)
    t=np.clip((Y-148)/36,0,1)
    dome=np.sin(np.pi*t)**2
    side=smooth((17-np.abs(X-edge))/14)
    amplitude=4.1 if sign>0 else 1.25
    dx=(amplitude*sign*weight*dome*side).astype("float32")
    colors=tile.copy()
    colors[...,:3]*=colors[...,3:4]
    result=cv2.remap(colors,XX-dx,YY,cv2.INTER_CUBIC,
                     borderMode=cv2.BORDER_CONSTANT)
    result[...,3]=np.clip(result[...,3],0,1)
    result[...,:3]/=np.maximum(result[...,3:4],1e-6)
    return np.clip(result,0,1)


def jaw_bottom(path):
    # Restrict the fill to the lower face. Taking the lowest y in each column
    # keeps the existing stroke directly above the painted neck.
    lower={}
    for x,y in path:
        lower[x]=max(y,lower.get(x,0))
    keys=np.array(sorted(lower))
    curve=np.interp(np.arange(int(OX),int(OX+X.shape[1])),keys,[lower[k] for k in keys])
    curve=cv2.GaussianBlur(curve.reshape(1,-1).astype("float32"),(9,1),1.4)[0]
    return np.broadcast_to(curve,Y.shape)


def neutral_patch(path):
    rgb=np.asarray(Image.open(path).convert("RGBA"),dtype="float32")/255
    return cv2.remap(rgb,(X-20)/.9375-203,Y/.9375-51,cv2.INTER_LINEAR)


def neck_mask(signed_yaw):
    # The visible lower neck follows the V of the fixed collar.
    depth=smooth((202-Y)/26)
    rows=(202,204,206,208,210,212,214,216,218,220,222,224)
    left=np.interp(Y,rows,(307,309,311,312,314,316,318,319.5,321,322,323,324))
    right=np.interp(Y,rows,(337,335,334,332,331,329,327,326,324.5,324,323.8,323))
    left+=signed_yaw*4.8*depth-4*depth
    right+=signed_yaw*4.2*depth+4*depth
    bounds=smooth((X-left+.85)/1.7)*smooth((right+.85-X)/1.7)
    return bounds*smooth((224-Y)/3)*smooth((Y-158)/12)


def paint_neck(tile, angle, jaw, neutral):
    rgb=tile[...,:3]
    alpha=tile[...,3]
    base=jaw_bottom(jaw)
    local=smooth((Y-base-.4)/2.0)*smooth((Y-164)/8)
    area=smooth((X-275)/11)*smooth((374-X)/12)
    neck=neck_mask(angle/16)
    warm=smooth((rgb[...,0]-rgb[...,2]-.015)/.080)*smooth((rgb[...,0]-.31)/.22)
    # Erase warm remnants of the previous moving neck. Restore the surrounding
    # dark locks first, then lay down one neck that meets the common collar.
    ink=np.uint8(np.rint(rgb*255))
    remove=(local*area*warm>.40)&(Y<208)&(alpha>.14)
    # The small inpaint fills exposed pixels left of/right of the new neck.
    repaired=cv2.inpaint(ink,remove.astype("uint8"),3,cv2.INPAINT_TELEA).astype("float32")/255
    dark=np.broadcast_to(np.array([.156,.144,.216],np.float32),rgb.shape)
    back=np.where((repaired[...,0]<.50)[...,None],repaired,dark)
    falloff=smooth((207-Y)/8)
    repair_weight=local*area*warm*falloff
    rgb=rgb+(back-rgb)*repair_weight[...,None]
    # Warm shadow starts just below the chin and softens down the full neck.
    shade=(1-smooth((Y-base-2)/13))*.82
    light=np.array([246,204,188],dtype="float32")/255
    dark_skin=np.array([196,143,128],dtype="float32")/255
    stem=light+(dark_skin-light)*shade[...,None]
    merge_bottom=smooth((Y-210)/10)*smooth((neutral[...,0]-neutral[...,2]-.055)/.09)
    stem=stem+(neutral[...,:3]-stem)*merge_bottom[...,None]
    # Below the jaw, retire the moving artwork before the neckline. The clavicle
    # shading is part of the new neck and crosses the old fade with certainty.
    alpha=alpha*(1-smooth((Y-188)/15)*local)
    new_alpha=neck*local
    premult=rgb*alpha[...,None]*(1-new_alpha[...,None])+stem*new_alpha[...,None]
    opacity=alpha+(1-alpha)*new_alpha
    result=np.dstack((premult/np.maximum(opacity[...,None],1e-6),opacity))
    return np.clip(result,0,1)


def common_collar(old, clean, output):
    # Above the base of the painted neckline, the original idle skin is
    # retired. Keep the source blouse/trim and the lower skin inside its V.
    r=np.asarray(Image.open(old).convert("RGBA"),dtype="float32")/255
    sy,sx=np.indices(r.shape[:2],dtype="float32")
    y=(sy+51)*.9375
    x=(sx+203)*.9375+20
    warm=smooth((r[...,0]-r[...,2]-.025)/.06)
    center=smooth((x-295)/8)*smooth((350-x)/8)
    erase=warm*center*(1-smooth((y-198)/5))
    r[...,3]*=1-erase
    raw=np.asarray(Image.open(clean).convert("RGBA"),dtype="float32")/255
    rr,gg,bb=raw[...,:3].transpose(2,0,1)
    hair=smooth((.63-rr)/.24)*smooth((bb-rr-.018)/.055)
    rear=hair*smooth((y-176)/15)*smooth((abs(x-323)-15)/9)
    r[...,3]=np.maximum(r[...,3],raw[...,3]*rear)
    save(r,output)


def save(array,path):
    Image.fromarray(np.uint8(np.rint(np.clip(array,0,1)*255))).save(path,optimize=True)


def main(base,clean_body,out):
    out.mkdir(parents=True,exist_ok=True)
    for f in base.glob("*.png"):
        if not f.name.startswith(("texture_","Turn")) and f.name!="Body0000.png":
            copyfile(f,out/f.name)
    for name in ("sprites","placements","art-face-keys","ear-keys","head-landmarks",
                 "head-warp","uniform-keys","turn-features","turn-plates"):
        copyfile(base/(name+".csv"),out/(name+".csv"))
    code=(base/"TrackingModel.java").read_text(encoding="utf8")
    code=code.replace("tracking-v15","tracking-v16").replace("追従 v15","追従 v16")
    code=code.replace("(y-183f/.9375f)/(29f/.9375f)","(y-176f/.9375f)/(20f/.9375f)")
    code=code.replace("24,18,(xy,j,k)->anchorLowerHead","44,26,(xy,j,k)->anchorLowerHead")
    (out/"TrackingModel.java").write_text(code,encoding="utf8")
    common_collar(base/"Body0000.png",clean_body,out/"Body0000.png")
    neutral=neutral_patch(clean_body)
    for row in (out/"turn-plates.csv").read_text(encoding="ascii").splitlines():
        name,k=row.split(",")
        angle=float(k)
        face,fringe=[texture(base/f"Turn{part}{name}.png") for part in ("Head","Fringe")]
        jaw,_=contour(frame(face))
        head=make_head_warp(face,angle,jaw)
        fringe=make_head_warp(fringe,angle,jaw)
        curved,_=contour(frame(head))
        head=paint_neck(head,angle,curved,neutral)
        save(head,out/f"TurnHead{name}.png")
        save(fringe,out/f"TurnFringe{name}.png")
    (out/"v16-build.json").write_text(json.dumps({"center":CHEEK_CENTER,"radius":CHEEK_RADIUS,
        "maximum_pixel_displacement":{"right":4.1,"left":1.25},"shared_collar_y":202},indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("v15",type=Path)
    p.add_argument("original_idle_sprite",type=Path)
    p.add_argument("work",type=Path)
    a=p.parse_args()
    main(a.v15,a.original_idle_sprite,a.work)
