"""Fine-tune the last tonal differences at the center of the greeting cuff seam."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v130/source"))
from prepare_v130 import (ANCHOR,ARTS,BG,L,T,R,B,X,Y,SEAM_GUIDE,SCALE,copy_inputs,
                          apply,dark_detail,neighbor_delta,rendered_contrast,rgb,skin,stroke,window,write_json)


def seam_fit(source,x,y,frame,art):
    u=np.float32((X-20)/SCALE-x)
    v=np.float32(Y/SCALE-y)
    exact=rendered_contrast(art)
    old=rendered_contrast(frame)
    guide=stroke(SEAM_GUIDE,6,1)
    samples=(guide>.56)&(exact>7)&(Y>=311)&(X>=209)&(X<239)
    h,w=source.shape[:2]
    sy,sx=np.mgrid[:h,:w].astype(np.float32)
    pos_x=(sx+x)*SCALE+20-L
    pos_y=(sy+y)*SCALE-T
    allowed=stroke(SEAM_GUIDE,9,1)*window(219,314,230,331,1.6)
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
    basis_screen=[]
    neighborhood=(X>=218)&(X<=230)&(Y>=320)&(Y<=330)
    for a,b in zip(ys,xs,strict=True):
        basis[a-j0,b-i0]=source[a,b,3]/255
        projected=cv2.remap(basis,pos_u,pos_v,cv2.INTER_LINEAR)
        basis_screen.append(projected[neighborhood])
        basis_tone.append(dark_detail(np.repeat(projected[...,None],3,axis=2))[samples])
        basis[a-j0,b-i0]=0
    tone=np.array(basis_tone,dtype=np.float64).T
    residual=exact[samples]-old[samples]
    xx=X[samples]
    middle=(xx>=221)&(xx<227)
    right=xx>=233
    screen=np.array(basis_screen,dtype=np.float64).T
    screen_residual=(exact-old)[neighborhood]
    target_pixels=((X[neighborhood]>=221)&(X[neighborhood]<227)&
                   (guide[neighborhood]>.56)&(exact[neighborhood]>7)&
                   (np.abs(screen_residual)>.58))
    target=np.where(target_pixels,-.78*np.sign(screen_residual),0)
    point_weight=np.where(target_pixels,16,4)
    avg=tone.mean(axis=0)
    grid={(a,b):i for i,(a,b) in enumerate(zip(ys,xs,strict=True))}
    smooth=[]
    for (a,b),i in grid.items():
        for neighbor in ((a+1,b),(a,b+1)):
            if neighbor in grid:
                row=np.zeros(len(grid),np.float64)
                row[i]=.14
                row[grid[neighbor]]=-.14
                smooth.append(row)
    system=np.vstack((screen*point_weight[:,None],np.eye(len(avg))*.19,
                      np.array(smooth),avg[None]*320))
    rhs=np.concatenate((target*point_weight,np.zeros(len(avg)+len(smooth)+1)))
    normal=system.T@system
    goal=system.T@rhs
    diagonal=np.diag(normal)
    limit=2
    weights=np.clip(np.rint(np.linalg.lstsq(system,rhs,rcond=None)[0]),-limit,limit)
    gradient=normal@weights-goal
    # Revisit rounding on the actual texture grid. Each accepted step
    # improves the center fit and the unchanged-mean constraint.
    for _ in range(240):
        down=np.where(weights>-limit,diagonal-2*gradient,np.inf)
        up=np.where(weights<limit,diagonal+2*gradient,np.inf)
        i,j=int(down.argmin()),int(up.argmin())
        if min(down[i],up[j])>=-1e-7:
            break
        k,delta=(i,-1) if down[i]<=up[j] else (j,1)
        weights[k]+=delta
        gradient+=normal[:,k]*delta
    pixels=np.zeros((h,w),np.float32)
    pixels[ys,xs]=weights
    source_y=source[...,0].astype(np.float32)
    pixels=np.maximum(pixels,-source_y)
    projected=cv2.remap(pixels*(source[...,3].astype(np.float32)/255),u,v,cv2.INTER_LINEAR)
    prediction=old[samples]+tone@pixels[ys,xs]
    report={"sample_pixels":int(samples.sum()),"adjusted_texels":int(np.count_nonzero(pixels)),
        "predicted_mean_contrast":round(float(prediction.mean()),4),
        "old_mean_contrast":round(float(old[samples].mean()),4),
        "ref_mean_contrast":round(float(exact[samples].mean()),4),
        "target_screen_pixels":np.column_stack((X[neighborhood][target_pixels],Y[neighborhood][target_pixels])).tolist(),
        "predicted_local_error":round(float(np.abs(prediction-exact[samples]).mean()),4),
        "middle_section_x":[221,227],
        "middle_section_error":[round(float(np.abs(vals[middle]-exact[samples][middle]).mean()),4)
                                for vals in (old[samples],prediction)],
        "right_section_error":[round(float(np.abs(vals[right]-exact[samples][right]).mean()),4)
                               for vals in (old[samples],prediction)]}
    return pixels,projected,report


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    sequence=np.memmap(base/"compare/continuity-v130.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    params=np.loadtxt(base/"compare/continuity-v130.csv",delimiter=",")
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
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v130","tracking-v131").replace("追従 v130","追従 v131"),encoding="utf-8")
    (out/"preview").mkdir(parents=True,exist_ok=True)
    write_json(out/"preview/edits.json",{"reference":ARTS[ANCHOR].relative_to(DEV).as_posix(),
        "reference_translation_px":[0,0],"calibration":report,"alpha_unchanged":True,"changed_cels":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
