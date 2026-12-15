"""Refine the greeting's elbow hair, fingers and cuff on the v116 illustration cels."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v115/source"))
from prepare_v115 import ease,rgb,write_json

CONTOUR=DEV/"nagi-fullbody-new-art-v3-tracking-v113/art-fit/registered"
ARTS={23:CONTOUR/"wave-f008.png",
      66:DEV/"nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f066.png",
      68:CONTOUR/"wave-f053.png"}
SCALE=.9375
X,Y=np.meshgrid(np.arange(640,dtype=np.float32),np.arange(960,dtype=np.float32))
# Fingertips after translating the reference wrist to the model wrist.
# The roots and the cuff stay on the existing arm trajectory.
FINGERS={
    66:(((199,227),(202,228)),((185,232),(187,232)),((175,242),(178,243)),
        ((172,261),(176,261)),((225,252),(228,248))),
    68:(((156,243),(156,243)),((142,253),(141,252)),((143,265),(142,265)),
        ((146,283),(146,283)),((192,252),(191,250))),
}
LATE_BOX=(115,194,298,386)


def ramp(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)


def roi(l,t,r,b):
    return ramp((X-l)/13)*ramp((r-X)/13)*ramp((Y-t)/12)*ramp((b-Y)/12)


def copy_inputs(base,work):
    for file in base.iterdir():
        if file.is_file() and file.suffix in (".png",".csv",".java") and not file.name.startswith("texture_"):
            copyfile(file,work/file.name)


def early_edge(frame,art):
    """Keep the front edge of the sleeve and remove the narrow hair strip outside it."""
    yslice=slice(270,379)
    rows=frame[yslice,175:264].astype(np.float32)
    dist=np.abs(rows-[244,245,248]).max(axis=2)
    foreground=dist>32
    # Consecutive light pixels detect fabric, with dark hair and thin
    # antialiased contour pixels excluded.
    cloth=(rows[...,0]>179)&(rows[...,0]<239)&(rows[...,2]>rows[...,0]+3)
    cloth=(np.apply_along_axis(lambda row: np.convolve(row,np.ones(6),mode="same"),1,cloth)>=5)
    first=np.argmax(foreground,axis=1)+175
    material=np.argmax(cloth,axis=1)+175
    art_dist=np.max(abs(art[yslice,175:264].astype(np.float32)-[244,245,248]),axis=2)
    art_position=np.argmax(art_dist>32,axis=1)+175
    span=np.clip(material-first,0,13)
    y=np.arange(270,379)
    smooth=lambda row:cv2.GaussianBlur(np.asarray(row,dtype=np.float32).reshape(-1,1),(1,0),2.0).ravel()
    # At the elbow apex, the reference only calls for a few pixels of
    # silhouette change. Replace the remaining dark material with cloth.
    trim=smooth(np.clip((art_position-first)*.55+span*.12,0,4.3))
    envelope=ramp((y-281)/24)*ramp((369-y)/19)
    trim*=envelope
    # Replacement textile is sampled just inside the same sleeve. The
    # interior wrinkle and reflected gray stay local to the elbow.
    sample_x=np.clip(smooth(material).astype(int)+4,183,251)
    dye=frame[y,sample_x].astype(np.float32)
    rr=rows[...,0]
    left=np.tile(np.arange(175,264),(len(y),1))
    figure=np.clip((span[:,None]-3)/4,0,1)
    amount=ramp((164-rr)/32)*figure*envelope[:,None]*ramp((material[:,None]+1-left)/4)
    amount*=ramp((left-first[:,None]+1)/2)*.94
    # Reintroduce a thin boundary line along the visible sleeve edge.
    amount*=.68+.32*ramp((left-first[:,None]-trim[:,None])/3)
    shade=np.zeros(frame.shape,np.float32)
    shade[yslice,175:264]=(dye[:,None]-rows)*amount[...,None]
    alpha=np.zeros(frame.shape[:2],np.float32)
    alpha[yslice,175:264]=(1-ramp((left-(first[:,None]+trim[:,None])+.6)/2))*trim[:,None].clip(0,1)
    return shade,alpha


def field_from_fingers(frame):
    field=np.zeros((960,640,2),np.float32)
    total=np.zeros((960,640),np.float32)
    for (x,y),(u,v) in FINGERS[frame]:
        w=np.exp(-((X-u)**2+(Y-v)**2)/108).astype(np.float32)
        field+=w[...,None]*np.float32([x-u,y-v])
        total+=w
    field/=np.maximum(total[...,None],1.)
    field*=ramp((294-Y)/26)[...,None]
    return field


def mapping(src,dst,box):
    """Map a local correction through short motion steps, without changing timing."""
    l,t,r,b=box
    images=[cv2.cvtColor(im[t:b,l:r],cv2.COLOR_RGB2GRAY) for im in (src,dst)]
    flow=cv2.calcOpticalFlowFarneback(*images,None,.55,3,19,4,5,1.15,0)
    return X[t:b,l:r]+flow[...,0],Y[t:b,l:r]+flow[...,1]


def sleeve_delta(frame,art):
    l,t,r,b=LATE_BOX
    mx,my=mapping(frame,art,LATE_BOX)
    aligned=cv2.remap(art,mx,my,cv2.INTER_LINEAR).astype(np.float32)
    base=frame[t:b,l:r].astype(np.float32)
    def textile(im):
        rr,gg,bb=im.transpose(2,0,1)
        return (rr>148)&(rr<241)&(bb>rr+5)&(bb>gg+8)
    support=(textile(base)&textile(aligned)).astype(np.float32)
    support=cv2.GaussianBlur(cv2.erode(support,np.ones((3,3),np.uint8)),(0,0),.85)
    local=roi(190,291,282,376)[t:b,l:r]
    # Transfer supported shading toward the neighboring fold in the
    # original. Limit amplitude to avoid drawing two crease lines.
    delta=np.zeros(frame.shape,np.float32)
    delta[t:b,l:r]=np.clip(aligned-base,-65,65)*support[...,None]*local[...,None]*.65
    return delta


def apply(path,x,y,flow,shade,erase):
    im=np.array(Image.open(path).convert("RGBA"),dtype=np.float32)/255
    h,w=im.shape[:2]
    yy,xx=np.mgrid[:h,:w].astype(np.float32)
    u,v=(xx+x)*SCALE+20,(yy+y)*SCALE
    sample=lambda layer:cv2.remap(layer,u,v,cv2.INTER_LINEAR)
    delta=sample(flow)/SCALE
    im[...,:3]*=im[...,3:4]
    mapped=cv2.remap(im,(xx+delta[...,0]).astype(np.float32),(yy+delta[...,1]).astype(np.float32),cv2.INTER_LINEAR)
    alpha=mapped[...,3:4]
    rgb=mapped[...,:3]/np.maximum(alpha,.00001)+sample(shade)/255*ramp((alpha-.62)/.32)
    alpha=alpha*(1-sample(erase)[...,None])
    result=np.clip(np.dstack((rgb,alpha)),0,1)
    Image.fromarray((result*255+.5).astype(np.uint8)).save(path,optimize=True)


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    raws=np.memmap(base/"compare/continuity-v116.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    selected=np.loadtxt(base/"compare/continuity-v116.csv",delimiter=",")[:,0].round().astype(int)
    refs={f:rgb(path) for f,path in ARTS.items()}
    fields={f:(field_from_fingers(f),sleeve_delta(raws[f],art)) for f,art in refs.items() if f in FINGERS}
    entries=[]
    seen=set()
    for row in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        name,x,y,order,*keys=row
        if not name.startswith("WaveJoined") or order!="100" or len(keys)!=1:
            continue
        selector=int(keys[0])
        frame=next((f for f in range(20,77) if selected[f]==selector),None)
        if frame is None or selector in seen:
            continue
        flow=np.zeros((960,640,2),np.float32)
        shade=np.zeros((960,640,3),np.float32)
        erase=np.zeros((960,640),np.float32)
        weights={}
        if 20<=frame<=27:
            strength=ease((frame-20)/3)*ease((27-frame)/4)
            if strength<=0:
                continue
            shade,erase=early_edge(raws[frame],refs[23])
            shade*=strength
            erase*=strength
            weights[23]=strength
        elif 62<frame<74:
            local=ease((frame-62)/4)*ease((74-frame)/6)
            fpart=ease((frame-66)/2)
            l,t,r,b=LATE_BOX
            for anchor,amount in ((66,1-fpart),(68,fpart)):
                if amount<=0:
                    continue
                mx,my=mapping(raws[frame],raws[anchor],LATE_BOX)
                for delta,values in zip((flow,shade),fields[anchor],strict=True):
                    delta[t:b,l:r]+=cv2.remap(values,mx,my,cv2.INTER_LINEAR)*local*amount
                weights[anchor]=local*amount
        else:
            continue
        apply(work/f"{name}.png",int(x),int(y),flow,shade,erase)
        seen.add(selector)
        entries.append({"frame":frame,"selector":selector,"weights":weights})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v116","tracking-v117").replace("追従 v116","追従 v117"),encoding="utf-8")
    relative=lambda path:path.relative_to(DEV).as_posix()
    write_json(out/"preview/edits.json",{"reference_frames":{f:relative(path) for f,path in ARTS.items()},
        "finger_points_model_to_art_with_wrist_aligned":FINGERS,"cels":entries,"changed_cels":len(entries)})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","work","out"):
        parser.add_argument(arg,type=Path)
    prepare(**vars(parser.parse_args()))
