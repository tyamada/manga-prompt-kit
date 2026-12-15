"""Replace distal hand silhouettes and redraw local folds for the v118 greeting."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v117/source"))
from prepare_v117 import ARTS, SCALE, copy_inputs, ease, ramp, rgb, write_json

BOX=(112,195,299,382)
L,T,R,B=BOX
X,Y=np.meshgrid(np.arange(L,R,dtype=np.float32),np.arange(T,B,dtype=np.float32))
HAND_TRANSLATION={66:(-2,-10),68:(0,0)}
WRIST_LINE={66:294,68:295}
# Shoulder and sleeve outline belong to the existing sprite. These anchors
# register just the cuff seam and the forearm fabric below it.
SLEEVE_POINTS={
    66:(((214,303),(232,297),(240,361)),((212,294),(229,292),(241,360))),
    68:(((198,300),(220,302),(243,359)),((199,300),(221,304),(241,361))),
}


def signed(mask):
    inside=cv2.distanceTransform(mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    outside=cv2.distanceTransform(1-mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    return np.float32(inside-outside)


def hand(image):
    rr,gg,bb=image.astype(np.int16).transpose(2,0,1)
    skin=(rr-gg>15)&(rr-bb>22)&(rr>122)&(Y<310)
    count,label,stats,_=cv2.connectedComponentsWithStats(np.uint8(skin))
    if count<2:
        raise ValueError("Could not isolate the waving hand.")
    skin=np.uint8(label==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]))
    sdf=signed(skin)
    # Retain the drawn outline beside the skin. Sky stays transparent.
    contrast=np.abs(image.astype(np.float32)-[244,245,248]).max(axis=2)
    ink=(sdf>=-2.05)&(contrast>35)&(rr<231)&(Y<310)
    contour=cv2.morphologyEx(np.uint8(ink|skin),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    return signed(contour),skin


def remap(pixels,u,v,fill=0):
    return cv2.remap(pixels,u-L,v-T,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=fill)


def correspondence(current,anchor):
    gray=[cv2.cvtColor(img,cv2.COLOR_RGB2GRAY) for img in (current,anchor)]
    flow=cv2.calcOpticalFlowFarneback(*gray,None,.53,3,17,4,5,1.12,0)
    return X+flow[...,0],Y+flow[...,1]


def sleeve_colors(frame,art,key):
    pair=SLEEVE_POINTS[key]
    affine=cv2.getAffineTransform(*[np.float32(x)-np.float32([L,T]) for x in pair])
    ref=cv2.warpAffine(art,affine,(R-L,B-T),flags=cv2.INTER_CUBIC,borderValue=(244,245,248)).astype(np.float32)
    old=frame.astype(np.float32)

    def fabric(pixels):
        rr,gg,bb=pixels.transpose(2,0,1)
        return np.uint8((rr>149)&(rr<241)&(bb-rr>5)&(bb-gg>7))

    mask=np.uint8(fabric(old)&fabric(ref))
    cloth=cv2.GaussianBlur(cv2.erode(mask.astype(np.float32),np.ones((3,3),np.uint8)),(0,0),1.0)
    window=ramp((X-187)/14)*ramp((275-X)/13)*ramp((Y-306)/8)*ramp((371-Y)/10)
    # Use one set of wrinkle strokes. The broad local tone of the old
    # sleeve remains, but its high frequency creases are subtracted
    # as the aligned drawing lines are applied.
    original_low=cv2.GaussianBlur(old,(0,0),4)
    reference_low=cv2.GaussianBlur(ref,(0,0),4)
    expected=original_low*.72+reference_low*.28+1.04*(ref-reference_low)
    return np.clip(expected-old,-57,57)*(cloth*window*.88)[...,None]


def reference(art,frame,key):
    dx,dy=HAND_TRANSLATION[key]
    registered=cv2.warpAffine(art,np.float32(((1,0,dx),(0,1,dy))),(R-L,B-T),
                              flags=cv2.INTER_LINEAR,borderValue=(244,245,248))
    sdf,skin=hand(registered)
    _,old_skin=hand(frame)
    interior=cv2.erode(skin,np.ones((3,3),np.uint8)).astype(bool)
    source=cv2.erode(old_skin,np.ones((3,3),np.uint8)).astype(bool)
    color=np.clip(np.median(frame[source],axis=0)-np.median(registered[interior],axis=0),-15,15)
    clean=registered.astype(np.float32)+color
    # Extend the last foreground color underneath its antialiased
    # boundary. This keeps the background from whitening dark strokes.
    nearest=cv2.distanceTransformWithLabels(np.uint8(sdf<0),cv2.DIST_L2,5,
                                             labelType=cv2.DIST_LABEL_PIXEL)[1]
    lookup=np.zeros((int(nearest.max())+1,3),np.float32)
    lookup[nearest[sdf>0]]=clean[sdf>0]
    clean=lookup[nearest]
    gate=ramp((WRIST_LINE[key]-Y)/14)*ramp((252-X)/12)
    return sdf,clean,gate,sleeve_colors(frame,art,key)


def hand_alignment(current,anchor):
    """Align an anchor hand with the moving wrist and palm by a rigid 2D fit."""
    _,a=hand(current)
    _,b=hand(anchor)
    center=lambda mask:np.array(cv2.findNonZero(mask),np.float32).reshape(-1,2).mean(axis=0)
    ca,cb=center(a),center(b)
    rotation=np.eye(2,3,dtype=np.float32)
    rotation[:,2]=cb-ca
    try:
        _,rotation=cv2.findTransformECC(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.5),
            cv2.GaussianBlur(b.astype(np.float32),(0,0),1.5),rotation,cv2.MOTION_EUCLIDEAN,
            (cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,.00005),None,3)
    except cv2.error:
        rotation=np.eye(2,3,dtype=np.float32)
        rotation[:,2]=cb-ca
    ux=X-L
    uy=Y-T
    mx=L+rotation[0,0]*ux+rotation[0,1]*uy+rotation[0,2]
    my=T+rotation[1,0]*ux+rotation[1,1]*uy+rotation[1,2]
    aligned=remap(b.astype(np.float32),mx,my)>.5
    quality=np.count_nonzero((a>0)&aligned)/max(1,np.count_nonzero((a>0)|aligned))
    return mx,my,quality


def patch(current,anchors,step):
    current_sdf,_=hand(current)
    target_sdf=np.zeros_like(current_sdf)
    target_rgb=np.zeros((*current_sdf.shape,3),np.float32)
    color_weight=np.zeros_like(current_sdf)
    gate=np.zeros_like(current_sdf)
    fold=np.zeros_like(target_rgb)
    frac=ease((step-66)/2)
    strength=ease((step-62)/4)*ease((74-step)/6)
    for key,amount in ((66,1-frac),(68,frac)):
        if amount<=0:
            continue
        old,(sdf,color,mask,shade)=anchors[key]
        mx,my,quality=hand_alignment(current,old)
        reliable=.5+.5*float(ramp((quality-.65)/.23))
        shape=remap(sdf,mx,my,-195)
        target_sdf+=(current_sdf+(shape-current_sdf)*reliable)*amount
        support=amount*ramp((shape+3)/4)
        target_rgb+=remap(color,mx,my)*support[...,None]
        color_weight+=support
        gate+=remap(mask,mx,my)*amount*reliable
        mx,my=correspondence(current,old)
        fold+=remap(shade,mx,my)*amount*strength
    # One silhouette crosses the in-between pose. Keep color support
    # attached to that silhouette, even when one source finger is absent.
    target_rgb=np.where(color_weight[...,None]>.03,
                        target_rgb/np.maximum(color_weight[...,None],.03),current)
    shape_strength=gate*strength
    desired=current_sdf+(target_sdf-current_sdf)*shape_strength
    opacity=ramp((desired+.95)/1.9)
    replace=ramp((np.maximum(current_sdf,desired)+2.1)/2.)
    replace*=ramp(shape_strength/.84)
    if step not in anchors:
        # Across the turn use a continuous displacement of the existing fingers.
        # Combining two 2D hand drawings at a large angle can close a finger gap.
        normal_x=cv2.Sobel(current_sdf,cv2.CV_32F,1,0,ksize=3,scale=.125)
        normal_y=cv2.Sobel(current_sdf,cv2.CV_32F,0,1,ksize=3,scale=.125)
        length=np.maximum(np.hypot(normal_x,normal_y),.1)
        amount=np.clip((desired-current_sdf)*.72,-1.65,1.65)
        amount*=1-ramp((np.abs(current_sdf)-1)/6)
        hand_flow=np.dstack((normal_x/length*amount,normal_y/length*amount))
        return opacity,np.zeros_like(replace),target_rgb,fold,hand_flow
    return opacity,replace,target_rgb,fold,np.zeros((*current_sdf.shape,2),np.float32)


def apply_sprite(path,sprite_x,sprite_y,fields):
    image=np.array(Image.open(path).convert("RGBA"),np.float32)/255
    h,w=image.shape[:2]
    yy,xx=np.mgrid[:h,:w].astype(np.float32)
    u,v=(xx+sprite_x)*SCALE+20,(yy+sprite_y)*SCALE
    opacity,replace,color,fold,flow=(remap(f,u,v) for f in fields)
    if np.any(flow):
        image[...,:3]*=image[...,3:4]
        image=cv2.remap(image,xx+flow[...,0]/SCALE,yy+flow[...,1]/SCALE,cv2.INTER_LINEAR)
        image[...,:3]/=np.maximum(image[...,3:4],1e-6)
    base_rgb,alpha=image[...,:3],image[...,3]
    weight=replace[...,None]
    old_alpha=alpha[...,None]
    new_alpha=opacity[...,None]*weight+old_alpha*(1-weight)
    old_color=np.clip(base_rgb+fold/255*ramp((old_alpha-.65)/.32),0,1)
    premultiplied=color/255*opacity[...,None]*weight+old_color*old_alpha*(1-weight)
    result=np.dstack((premultiplied/np.maximum(new_alpha,1e-6),new_alpha))
    Image.fromarray(np.uint8(np.clip(result,0,1)*255+.5)).save(path,optimize=True)


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    frames=np.memmap(base/"compare/continuity-v117.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    parameters=np.loadtxt(base/"compare/continuity-v117.csv",delimiter=",")
    anchors={}
    for key in HAND_TRANSLATION:
        frame=frames[key,T:B,L:R]
        anchors[key]=(frame,reference(rgb(ARTS[key])[T:B,L:R],frame,key))
    selectors={int(round(parameters[f,0])):f for f in range(63,74)}
    records=[]
    for name,x,y,order,*ids in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if not name.startswith("WaveJoined") or order!="100" or len(ids)!=1:
            continue
        selector=int(ids[0])
        if selector in selectors:
            f=selectors[selector]
            fields=patch(frames[f,T:B,L:R],anchors,f)
            apply_sprite(work/f"{name}.png",int(x),int(y),fields)
            records.append({"frame":f,"selector":selector})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v117","tracking-v118").replace("追従 v117","追従 v118"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference_frames":{f:ARTS[f].relative_to(DEV).as_posix() for f in anchors},
        "wrist_alignment_px":HAND_TRANSLATION,"wrist_mask_cutoff_y":WRIST_LINE,"sleeve_alignment":SLEEVE_POINTS,
        "changed_cels":records})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
