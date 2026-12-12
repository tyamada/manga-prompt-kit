"""Align one rendered neckline to the five registered drawings."""
import argparse
import json
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
V16=ROOT.with_name(ROOT.name.removesuffix("17")+"16")
sys.path.insert(0,str(V16/"source"))
from prepare_v16 import BOX,X,Y,XX,YY,frame,texture,smooth,contour,jaw_bottom,neutral_patch,save
from compare_neck_collar_art import KEYS,bounds
from prepare_turn_art import get_art

X0,Y0,_,_=BOX
CONTROL_ROWS=(194,200,204,208,212,216,220,223,226,228,230,232)
BG=np.array([244,245,248],np.float32)/255


def over(top,bottom):
    ta,ba=top[...,3:4],bottom[...,3:4]
    alpha=ta+ba*(1-ta)
    color=(top[...,:3]*ta+bottom[...,:3]*ba*(1-ta))/np.maximum(alpha,1e-6)
    return np.concatenate((color,alpha),axis=2)


def exposed_skin(raster):
    """Return the registered neckline sides and the lowest connected V row."""
    samples=[]
    last=219
    for y in range(194,233):
        hit=bounds(raster,y)
        if hit is None:
            if y>=220:
                break
            continue
        samples.append((y,hit["left"],hit["right"]))
        last=y
    array=np.array(samples,dtype=float)
    sides=np.stack([np.interp(CONTROL_ROWS,array[:,0],array[:,col]) for col in (1,2)],axis=1)
    # There is one connected point after the last open row at the tip.
    end_x=float(array[-1,1:3].mean())
    sides=np.where((np.asarray(CONTROL_ROWS)>=last)[:,None],end_x,sides)
    return sides,float(last)


def smooth_keys(profiles,angle):
    """Interpolate the shoulder references without a slope jump at the keys."""
    n=len(KEYS)
    left=min(n-2,max(0,int(np.searchsorted(KEYS,angle,side="right")-1)))
    t=np.clip((angle-KEYS[left])/8,0,1)
    # Shape-preserving slopes. Turning points use zero derivative.
    values=np.asarray(profiles)
    d=np.diff(values,axis=0)
    mk=np.zeros_like(values)
    for i in range(1,n-1):
        a,b=d[i-1],d[i]
        both=a*b>0
        mk[i]=np.divide(2*a*b,a+b,out=np.zeros_like(a),where=both)
    mk[0],mk[-1]=d[0],d[-1]
    return ((2*t**3-3*t**2+1)*values[left]+(t**3-2*t**2+t)*mk[left]
            +(-2*t**3+3*t**2)*values[left+1]+(t**3-t**2)*mk[left+1])


def profiles():
    return [np.r_[sides.ravel(),tip] for angle,im,_ in get_art() if angle in KEYS
            for sides,tip in (exposed_skin(im),)]


def warp_collar(canonical,source,target):
    source_sides,source_end=source
    target_sides,target_end=target
    start=194.
    source_rows=np.array([177,188,start,200,204,208,212,216,220,source_end,236,242])
    target_rows=np.array([177,188,start,200,204,208,212,216,220,target_end,238,242])
    # Preserve the upper collar and the ribbon base while extending the tip.
    source_y=np.interp(Y,target_rows,source_rows).astype("float32")
    src_lr=[np.interp(source_y,CONTROL_ROWS,col) for col in source_sides.T]
    dst_lr=[np.interp(Y,CONTROL_ROWS,col) for col in target_sides.T]
    source_x=X.copy()
    for i in range(XX.shape[0]):
        l,r=src_lr[0][i,0],src_lr[1][i,0]
        dl,dr=dst_lr[0][i,0],dst_lr[1][i,0]
        # Keep the edges on the same shirt layer even where the V has narrowed
        # to a single pixel. Preserve the area near the outside hair locks.
        r=max(r,l+.6)
        dr=max(dr,dl+.6)
        outer_left=min(l,dl)-10
        outer_right=max(r,dr)+10
        inside=(X[i]>outer_left)&(X[i]<outer_right)
        source_x[i,inside]=np.interp(X[i,inside],(outer_left,dl,dr,outer_right),
                                          (outer_left,l,r,outer_right))
    # Vertical motion belongs to the inner V. Leave the outer collar and the
    # ribbon mostly at their original height.
    y_weight=smooth((X-dst_lr[0]+10)/10)*smooth((dst_lr[1]+10-X)/10)
    source_y=Y+(source_y-Y)*y_weight
    return cv2.remap(canonical,(source_x-X0).astype("float32"),(source_y-Y0).astype("float32"),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def build_patch(canonical,source_profile,target,face):
    collar=warp_collar(canonical,source_profile,target)
    curve,_=contour(frame(face))
    jaw=jaw_bottom(curve)
    # Own the entire neck seam in the replacement area. A new shadow starts
    # under the moving chin and blends only across the interior of the skin.
    below=smooth((Y-jaw-.6)/2.1)
    l=target[0][0,0]
    r=target[0][0,1]
    follow=1-smooth((Y-178)/16)
    mid=np.flatnonzero(curve[:,1]==int(round(jaw.max()-1)))
    chin=float(np.median(curve[mid,0])) if mid.size else (l+r)/2
    lean=np.clip(chin-(l+r)/2,-28,28)*.095
    left=l+(lean-2)*follow
    right=r+(lean+2)*follow
    skin=smooth((X-left+.75)/1.5)*smooth((right+.75-X)/1.5)
    edge=smooth((Y-169)/9)
    # Pull coherent dark hair colors from the same neutral canvas alongside
    # the neck. Leave the shirt/neck color transition to the single warped V.
    lookup=np.where(X<(l+r)/2,293.,351.).astype("float32")-X0
    shade_y=np.minimum(Y,190).astype("float32")-Y0
    back=cv2.remap(canonical,lookup,shade_y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    flat=np.array([.17,.155,.225],np.float32)
    dark=smooth((.51-back[...,0])/.19)
    back=flat+(back[...,:3]-flat)*dark[...,None]
    shade=(1-smooth((Y-jaw-1)/14))*.88
    base=np.array([247,206,192],np.float32)/255
    shadow=np.array([201,150,134],np.float32)/255
    stem=base+(shadow-base)*shade[...,None]
    upper=back+(stem-back)*skin[...,None]
    join=smooth((Y-190)/8)
    collar_rgb=collar[...,:3]
    # Keep the teal ribbon in the unwarped torso. Filling a displaced teal
    # pixel with nearby blouse color prevents spurs beside the extended V.
    red,green,blue=collar_rgb.transpose(2,0,1)
    teal=smooth((green-red-.065)/.10)*smooth((blue-red-.065)/.10)
    keep_ribbon=smooth((Y-208)/8)
    canon=canonical[...,:3]
    cr,cg,cb=canon.transpose(2,0,1)
    base_teal=smooth((cg-cr-.065)/.10)*smooth((cb-cr-.065)/.10)
    plain=np.array([.795,.778,.851],dtype="float32")
    clean=canon+(plain-canon)*(1-base_teal)[...,None]*.45
    protect=teal*keep_ribbon
    collar_rgb=collar_rgb+(clean-collar_rgb)*protect[...,None]
    collar_red,_,collar_blue=collar_rgb.transpose(2,0,1)
    collar_skin=smooth((collar_red-collar_blue-.044)/.095)*smooth((collar_red-.53)/.27)
    collar_rgb=collar_rgb+(stem-collar_rgb)*collar_skin[...,None]*.92
    rgb=upper+(collar_rgb-upper)*join[...,None]
    # Opacity is a continuous neighborhood around the neck and both collar
    # edges. The old sleeve, front hair outside it and lower ribbon stay put.
    shoulders=smooth((X-281)/11)*smooth((366-X)/11)
    matte=below*shoulders*edge*smooth((241-Y)/6)
    # Widen coverage exactly at the V's base so the previous outline cannot
    # peek through; all blending is in the blouse and hair surrounding it.
    patch=np.dstack((rgb,matte))
    return patch,matte


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for f in base.glob("*.png"):
        if not f.name.startswith(("texture_","Turn")):
            copyfile(f,work/f.name)
    for k in ("sprites","placements","art-face-keys","ear-keys","head-landmarks",
              "head-warp","uniform-keys","turn-features","turn-plates"):
        copyfile(base/(k+".csv"),work/(k+".csv"))
    code=(base/"TrackingModel.java").read_text(encoding="utf8")
    (work/"TrackingModel.java").write_text(code.replace("tracking-v16","tracking-v17")
                                          .replace("追従 v16","追従 v17"),encoding="utf8")
    common=neutral_patch(base/"Body0000.png")
    neutral=texture(base/"TurnHead064.png")
    canonical=over(neutral,common)
    # Use the shoulder pixels and rear hair already carried by v16. The RGB
    # at alpha < 1 is composited once against the shared render background.
    canonical[...,:3]=canonical[...,:3]*canonical[...,3:4]+BG*(1-canonical[...,3:4])
    canonical[...,3]=1
    canonical_profile=exposed_skin(frame(canonical))
    target_profiles=profiles()
    samples={}
    for row in (work/"turn-plates.csv").read_text(encoding="ascii").splitlines():
        name,number=row.split(",")
        angle=float(number)
        desired=smooth_keys(target_profiles,angle)
        target=(desired[:-1].reshape(-1,2),desired[-1])
        head,fringe=[texture(base/f"Turn{part}{name}.png") for part in ("Head","Fringe")]
        patch,matte=build_patch(canonical,canonical_profile,target,head)
        # This replacement owns its drawn neck, blouse and surrounding
        # junction. Cull any foreground fragment in the same exact region.
        save(over(patch,head),work/f"TurnHead{name}.png")
        fringe[...,3]*=1-matte
        save(fringe,work/f"TurnFringe{name}.png")
        if angle in KEYS:
            samples[str(angle)]={"bands":target[0].tolist(),"tip_y":target[1]}
    (work/"target-neckline.json").write_text(json.dumps({"rows":CONTROL_ROWS,"angles":samples},
                                          ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("v16",type=Path)
    p.add_argument("work",type=Path)
    a=p.parse_args()
    main(a.v16,a.work)
