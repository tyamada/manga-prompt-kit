"""Transfer registered collar folds and shade without changing the neckline."""
import argparse
import json
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
V17=ROOT.with_name(ROOT.name.removesuffix("18")+"17")
sys.path.insert(0,str(V17/"source"))
from prepare_v17 import (
    BOX,X,Y,KEYS,CONTROL_ROWS,exposed_skin,frame,get_art,neutral_patch,over,
    save,smooth,smooth_keys,texture,warp_collar,
)

X0,Y0,X1,Y1=BOX
SAMPLE_ZONE=(280,192,366,239)
COLLAR_LIMITS={
    -16:(285,357),-8:(283,356),0:(284,356),8:(280,353),16:(285,356),
}


def skin(rgb):
    r,g,b=rgb.transpose(2,0,1)
    return (r>=164/255)&(r-g>10/255)&(r-b>20/255)


def ribbon(rgb):
    r,g,b=rgb.transpose(2,0,1)
    return (g-r>.070)&(b-r>.059)&(r<.43)


def fabric(rgb):
    r,g,b=rgb.transpose(2,0,1)
    return (r>.47)&(b-r>-.020)&~skin(rgb)&~ribbon(rgb)


def reach(mask,size):
    return cv2.dilate(mask.astype("uint8"),np.ones((size,size),np.uint8)).astype(bool)


def matte(rgb,angle):
    """Keep fold lines next to cloth, and omit the existing hair and ribbon."""
    left,right=COLLAR_LIMITS[angle]
    silhouette=reach(fabric(rgb),3)&~skin(rgb)&~ribbon(rgb)
    region=(smooth((X-left+3)/6)*smooth((right+3-X)/6)*
            smooth((Y-191)/5)*smooth((240-Y)/5))
    return silhouette.astype("float32")*region


def suppress_specks(rgb):
    # Alignment of the original crop can leave isolated dark samples on bright
    # fabric. Keep connected crease/outline strokes and remove single specks.
    image=np.uint8(np.rint(rgb*255))
    median=cv2.medianBlur(image,3)
    specks=((image[...,0]<145)&(median[...,0]>166)&(Y>=195)&(Y<=236)).astype("uint8")
    count,ids,stats,_=cv2.connectedComponentsWithStats(specks,connectivity=8)
    tiny=np.zeros(count,dtype=bool)
    tiny[1:]=stats[1:,cv2.CC_STAT_AREA]<=2
    out=np.where(tiny[ids][...,None],median,image)
    return out.astype("float32")/255


def sources():
    data={}
    for a,raster,_ in get_art():
        if a not in KEYS:
            continue
        roi=raster[Y0:Y1,X0:X1].astype("float32")/255
        roi=suppress_specks(roi)
        collar=matte(roi,a)
        # Warp premultiplied color, so hair/skin outside the cutout never adds
        # a rim during interpolation.
        data[a]=(np.dstack((roi*collar[...,None],collar)),exposed_skin(raster))
    return data


def straight(raster):
    alpha=raster[...,3:4]
    return raster[...,:3]/np.maximum(alpha,1e-5)


def smooth_paint(image,alpha,sigma):
    weight=cv2.GaussianBlur(alpha,(0,0),sigma)[...,None]
    paint=cv2.GaussianBlur(image*alpha[...,None],(0,0),sigma)
    return paint/np.maximum(weight,1e-5)


def transfer(art,pose,reference):
    # Use original color and crease paths at all five keys. For angles in
    # between, first align their neck edges with the v17 measured geometry.
    low=int(np.clip(np.searchsorted(KEYS,pose,side="right")-1,0,len(KEYS)-2))
    a,b=KEYS[low:low+2]
    t=(pose-a)/(b-a)
    left,right=[warp_collar(art[k][0],art[k][1],reference) for k in (a,b)]
    alpha_a,alpha_b=left[...,3],right[...,3]
    ca,cb=straight(left),straight(right)
    p=float(smooth(t))
    alpha=(1-p)*alpha_a+p*alpha_b
    blend=((1-p)*left[...,:3]+p*right[...,:3])/np.maximum(alpha[...,None],1e-5)
    # Fine ink is drawn from a single original. Only soft shading is blended
    # where both drawings contain collar fabric.
    sigma=1.1
    va,vb=(smooth_paint(c,m,sigma) for c,m in ((ca,alpha_a),(cb,alpha_b)))
    sh=va+(vb-va)*p
    if p<.5:
        detail=ca-va
    else:
        detail=cb-vb
    weight=float(smooth(abs(p-.5)/.22))
    full=smooth((np.minimum(alpha_a,alpha_b)-.28)/.52)
    target=blend+(np.clip(sh+weight*detail,0,1)-blend)*full[...,None]
    return np.clip(target,0,1),alpha


def composite(head,fringe,body,art,angle,shape):
    previous=over(fringe,over(head,body))
    colors=previous[...,:3]
    target,coverage=transfer(art,angle,shape)
    # Keep the rendered neck and its antialias pixels exactly. At the edge of
    # the change, the existing hair and ribbon provide the surrounding color.
    hold=reach(skin(colors),3)|ribbon(colors)
    base=reach(fabric(colors),3)
    box=smooth((X-SAMPLE_ZONE[0])/7)*smooth((SAMPLE_ZONE[2]-X)/7)
    box*=smooth((Y-SAMPLE_ZONE[1])/5)*smooth((SAMPLE_ZONE[3]+1-Y)/5)
    alpha=coverage*box*base*(~hold)
    # The donor fills the interior, while the transition is only along fabric.
    patch=np.dstack((target,alpha))
    return over(patch,head),alpha


def main(base,work):
    work.mkdir(parents=True,exist_ok=True)
    for f in base.glob("*.png"):
        if not f.name.startswith(("texture_","Turn")):
            copyfile(f,work/f.name)
    for name in ("sprites","placements","art-face-keys","ear-keys","head-landmarks",
                 "head-warp","uniform-keys","turn-features","turn-plates"):
        copyfile(base/(name+".csv"),work/(name+".csv"))
    code=(base/"TrackingModel.java").read_text(encoding="utf8")
    (work/"TrackingModel.java").write_text(code.replace("tracking-v17","tracking-v18")
                                          .replace("追従 v17","追従 v18"),encoding="utf8")
    body=neutral_patch(base/"Body0000.png")
    art=sources()
    key_shapes=[np.r_[art[a][1][0].ravel(),art[a][1][1]] for a in KEYS]
    counts={}
    for row in (work/"turn-plates.csv").read_text(encoding="ascii").splitlines():
        name,angle=row.split(",")
        angle=float(angle)
        head,fringe=[texture(base/f"Turn{part}{name}.png") for part in ("Head","Fringe")]
        target=smooth_keys(key_shapes,angle)
        shape=(target[:-1].reshape(len(CONTROL_ROWS),2),target[-1])
        changed,alpha=composite(head,fringe,body,art,angle,shape)
        save(changed,work/f"TurnHead{name}.png")
        # The collar drawing should remain over stray foreground picture pixels
        # from the previous version, but stay clear of the upper hair.
        fringe[...,3]*=1-alpha
        save(fringe,work/f"TurnFringe{name}.png")
        if angle in KEYS:
            counts[str(angle)]=int((alpha>.5).sum())
    (work/"v18-collar-masks.json").write_text(json.dumps({"angles":KEYS,
        "pixels_with_art_coverage_over_50_percent":counts,"sample_box":SAMPLE_ZONE},
        ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("v17",type=Path)
    p.add_argument("work",type=Path)
    a=p.parse_args()
    main(a.v17,a.work)
