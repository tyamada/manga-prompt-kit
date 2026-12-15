"""Match the remaining local cuff ink to the reference under a fixed mean."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v125/source"))
from prepare_v125 import (ANCHOR,ARTS,BG,L,T,R,B,X,Y,SEAM_GUIDE,SCALE,copy_inputs,
                          dark_detail,ease,ramp,rgb,skin,stroke,track,window,write_json)


def seam_fit(source,x,y,frame,art):
    u=np.float32((X-20)/SCALE-x)
    v=np.float32(Y/SCALE-y)
    exact=dark_detail(art)
    old=dark_detail(frame)
    guide=stroke(SEAM_GUIDE,6,1)
    samples=(guide>.56)&(exact>7)&(Y>=311)&(X>=209)&(X<239)
    h,w=source.shape[:2]
    sy,sx=np.mgrid[:h,:w].astype(np.float32)
    pos_x=(sx+x)*SCALE+20-L
    pos_y=(sy+y)*SCALE-T
    allowed=stroke(SEAM_GUIDE,10,1)*window(213,306,242,333,3)
    band=ramp((X-213)/2)*(1-ramp((X-221)/2))+ramp((X-226)/2)*(1-ramp((X-240)/2))
    allowed*=np.minimum(band,1.)
    source_mask=cv2.remap(allowed,pos_x,pos_y,cv2.INTER_LINEAR)>.25
    source_mask&=source[...,3]>=98
    ys,xs=np.where(source_mask)
    # Cubism samples each texel bilinearly in this patch. Solve for
    # texture deltas using that same projection at full-body resolution.
    j0,j1=ys.min(),ys.max()+1
    i0,i1=xs.min(),xs.max()+1
    basis=np.zeros((j1-j0,i1-i0),np.float32)
    pos_u=u-float(i0)
    pos_v=v-float(j0)
    basis_tone=[]
    basis_color=[]
    for a,b in zip(ys,xs,strict=True):
        basis[a-j0,b-i0]=source[a,b,3]/255
        projected=cv2.remap(basis,pos_u,pos_v,cv2.INTER_LINEAR)
        basis_color.append(projected[samples])
        basis_tone.append(dark_detail(np.repeat(projected[...,None],3,axis=2))[samples])
        basis[a-j0,b-i0]=0
    tone=np.array(basis_tone,dtype=np.float64).T
    color=np.array(basis_color,dtype=np.float64).T
    residual=exact[samples]-old[samples]
    xx=X[samples]
    right=xx>=233
    darker_centre=(xx>=215)&(xx<221)
    darker_bend=(xx>=227)&(xx<233)
    compensation=darker_centre|darker_bend
    active=right|compensation
    target=np.zeros_like(residual)
    detail=residual[right]
    target[right]=.96*(detail-detail.mean())+.99*detail.mean()
    # Offset the mean change in the two neighbouring darker portions.
    # The neighbouring samples otherwise hold their existing tone.
    excess=np.where(compensation,np.maximum(-residual,0),0)
    target[compensation]=-float(target.sum())*excess[compensation]/float(excess.sum())
    point_weight=np.where(right,2.3,np.where(compensation,.9,.82))
    gray=[cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype(np.float32) for im in (art,frame)]
    luminance=(gray[0]-gray[1])[samples]
    luminance-=luminance[active].mean()
    luminance*=active
    avg=tone.mean(axis=0)
    grid={(a,b):i for i,(a,b) in enumerate(zip(ys,xs,strict=True))}
    smooth=[]
    for (a,b),i in grid.items():
        for neighbor in ((a+1,b),(a,b+1)):
            if neighbor in grid:
                row=np.zeros(len(grid),np.float64)
                row[i]=.27
                row[grid[neighbor]]=-.27
                smooth.append(row)
    group_rows=np.stack([tone[m].mean(axis=0) for m in (right,compensation)])
    group_rhs=np.array([target[m].mean() for m in (right,compensation)])
    system=np.vstack((tone*point_weight[:,None],color*.12,np.eye(len(avg))*.21,
                      np.array(smooth),avg[None]*60,group_rows*5.5))
    rhs=np.concatenate((target*point_weight,luminance*.12,np.zeros(len(avg)+len(smooth)+1),group_rhs*5.5))
    normal=system.T@system
    goal=system.T@rhs
    step=1/np.linalg.eigvalsh(normal)[-1]

    def bounded_zero_mean(value):
        low,high=-50000.,50000.
        for _ in range(30):
            middle=(low+high)/2
            projected=np.clip(value-middle*avg,-28,28)
            if avg@projected>0:
                low=middle
            else:
                high=middle
        return np.clip(value-(low+high)*.5*avg,-28,28)

    weights=np.zeros(len(avg))
    point=weights.copy()
    for i in range(360):
        following=bounded_zero_mean(point-step*(normal@point-goal))
        point=following+(following-weights)*(i/(i+3))
        weights=following
    pixels=np.zeros((h,w),np.float32)
    pixels[ys,xs]=np.rint(weights)
    source_y=source[...,0].astype(np.float32)
    pixels=np.maximum(pixels,-source_y)
    projected=cv2.remap(pixels*(source[...,3].astype(np.float32)/255),u,v,cv2.INTER_LINEAR)
    prediction=old[samples]+tone@pixels[ys,xs]
    report={"sample_pixels":int(samples.sum()),"adjusted_texels":int(np.count_nonzero(pixels)),
        "predicted_mean_contrast":round(float(prediction.mean()),4),
        "old_mean_contrast":round(float(old[samples].mean()),4),
        "ref_mean_contrast":round(float(exact[samples].mean()),4),
        "predicted_local_error":round(float(np.abs(prediction-exact[samples]).mean()),4),
        "right_section_x":[233,239],
        "right_section_contrast":[round(float(vals[right].mean()),4) for vals in (exact[samples],old[samples],prediction)],
        "right_section_error":[round(float(np.abs(vals[right]-exact[samples][right]).mean()),4)
                               for vals in (old[samples],prediction)]}
    return pixels,projected,report


def apply(path,delta):
    with Image.open(path) as im:
        rgba=np.array(im.convert("RGBA"))
    rgba[...,:3]=np.uint8(np.clip(rgba[...,:3].astype(np.float32)+delta[...,None],0,255)+.5)
    Image.fromarray(rgba).save(path,optimize=True)


def neighbor_delta(path,x,y,current,anchor,field,f):
    u,v=track(current,anchor)
    weight=ease((f-62)/4)*ease((69-f)/3)
    screen=cv2.remap(field,u,v,cv2.INTER_LINEAR)*weight
    protected=cv2.dilate(np.uint8(skin(current)),np.ones((9,9),np.uint8))
    screen[(protected>0)|(Y<=305)|(Y>=334)]=0
    with Image.open(path) as im:
        alpha=np.array(im.convert("RGBA"))[...,3]
    sy,sx=np.mgrid[:alpha.shape[0],:alpha.shape[1]].astype(np.float32)
    a,b=(sx+x)*SCALE+20-L,(sy+y)*SCALE-T
    delta=cv2.remap(screen,a,b,cv2.INTER_LINEAR)
    opacity=alpha.astype(np.float32)/255
    return delta*ramp((opacity-.38)/.24)/np.maximum(opacity,.45)


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    sequence=np.memmap(base/"compare/continuity-v125.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    params=np.loadtxt(base/"compare/continuity-v125.csv",delimiter=",")
    selectors={int(round(params[f,0])):f for f in range(63,69)}
    by_frame={}
    for name,x,y,order,*ids in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if name.startswith("WaveJoined") and order=="100" and len(ids)==1 and int(ids[0]) in selectors:
            sid=int(ids[0])
            by_frame[selectors[sid]]=(work/f"{name}.png",int(x),int(y),sid)
    anchor=sequence[ANCHOR,T:B,L:R]
    target=rgb(ARTS[ANCHOR])[T:B,L:R]
    path,x,y,_=by_frame[ANCHOR]
    with Image.open(path) as im:
        old=np.asarray(im.convert("RGBA"))
    delta,field,report=seam_fit(old,x,y,anchor,target)
    edits=[]
    for f,(path,x,y,selector) in sorted(by_frame.items()):
        update=delta if f==ANCHOR else neighbor_delta(path,x,y,sequence[f,T:B,L:R],anchor,field,f)
        apply(path,update)
        edits.append({"frame":f,"motion_s":(f-15)/30,"selector":selector})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v125","tracking-v126").replace("追従 v125","追従 v126"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference":ARTS[ANCHOR].relative_to(DEV).as_posix(),
        "reference_translation_px":[0,0],"calibration":report,"alpha_unchanged":True,"changed_cels":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
