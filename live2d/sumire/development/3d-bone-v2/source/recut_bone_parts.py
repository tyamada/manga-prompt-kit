"""Repartition the registered original art along the calibrated skeleton."""
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from palm_gesture import PalmPose, bind_arm, skeleton
from finger_cutouts import FINGERS, LIMITS, split

ROOT=Path(__file__).resolve().parents[1]
PARTS=ROOT/"source/parts"
VERIFY=ROOT/"verification"
SIZE=(512,1024)


def screen(name):
    x,y,_=skeleton()[name]
    return np.array([256+x,990-y])


def canvas(row):
    im=Image.new("RGBA",SIZE)
    with Image.open(PARTS/(row[0]+".png")) as source:
        im.paste(source,(int(row[4]),int(row[5])))
    return im


def save(row,im,name,order):
    box=im.getchannel("A").getbbox()
    if not box:
        raise ValueError(f"Empty cutout: {name}")
    im.crop(box).save(PARTS/(name+".png"))
    return [name,row[1],order,row[3],*box]


def partition(im,owned,overlap=2):
    original=np.asarray(im)
    alpha=original[:,:,3]
    back=(~owned).astype(np.uint8)
    size=2*overlap+1
    expanded=cv2.dilate(back,np.ones((size,size),np.uint8)).astype(bool)
    solid=cv2.erode((alpha==255).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    rgba_a=original.copy()
    rgba_b=original.copy()
    rgba_a[~owned,3]=0
    # Overlap inside opaque cloth/skin only. Keep the outer anti-aliasing
    # on its original owner so the silhouette never receives double alpha.
    rgba_b[owned&~(expanded&solid),3]=0
    a,b=(Image.fromarray(data) for data in (rgba_a,rgba_b))
    visible=np.asarray(Image.alpha_composite(b,a))
    if np.any(visible[alpha>0]!=original[alpha>0]) or np.any(visible[:,:,3]!=alpha):
        raise ValueError("Reconstituted cutout does not match the source")
    return a,b


def half_plane(origin,axis,x,y):
    axis=axis/np.linalg.norm(axis)
    return (x-origin[0])*axis[0]+(y-origin[1])*axis[1]


def head_face(row,xx,yy):
    name=row[0]
    t=0 if name=="HeadFront" else 1 if name=="HeadBow" else int(name[-2:])/10
    center=(screen("eyeR")+screen("eyeL"))*.5
    chin=screen("jaw")
    x=center[0]
    eye_y=center[1]+65*t
    jaw_y=max(eye_y+29,chin[1]+40*t)
    # Preserve overhanging fringe, rims and both eyelids around the face.
    border=[(x-65,eye_y-30),(x-43,eye_y-48),(x+43,eye_y-48),
            (x+68,eye_y-30),(x+67,eye_y+15),(x+48,jaw_y-2),
            (x+26,jaw_y+13),(x-26,jaw_y+13),(x-51,jaw_y-1),(x-67,eye_y+15)]
    mask=Image.new("1",SIZE)
    ImageDraw.Draw(mask).polygon(border,fill=1)
    return np.asarray(mask),np.array([x,eye_y])


def fingers(row,im,xx,yy,palm_cels):
    name=row[0]
    side="L" if name=="HandL" else "R"
    wrist,palm=(screen(k+side) for k in ("wrist","palm"))
    projected=screen("MiddleMCP"+side)
    if side=="R" and name in palm_cels:
        pose=PalmPose(bind_arm(),palm_cels[name])
        knuckle=pose.posed_fingers()["MiddleMCPR"][:2]
        projected=wrist+np.linalg.solve(pose.hand,knuckle-pose.wrist)
    axis=(palm-wrist)/np.linalg.norm(palm-wrist)
    distance=half_plane(wrist,axis,xx,yy)
    included=distance[np.asarray(im.getchannel("A"))>127]
    boundary=float(np.clip(np.dot(projected-wrist,axis),*np.quantile(included,[.42,.68])))
    return distance<boundary,wrist+boundary*axis


def visible_at_rest(name,mode):
    key=name.removeprefix("HairShell").removeprefix("Digits")
    return mode not in {"shade","entry","rise","palm"} and not key.startswith(("HeadMid","HeadBow"))


def recut():
    with (PARTS/"layers.csv").open() as f:
        rows=list(csv.reader(f))
    if any(row[0].startswith(("ForearmSleeve","HairShell","Digits")) for row in rows):
        raise ValueError("Regenerate prepare_art and prepare_bow_head before recutting")
    with (PARTS/"palm-visibility.csv").open() as f:
        palms={name:(float(lo)+float(hi))/2 for name,lo,hi in csv.reader(f)}
    palms.update(HandR=0,HandRPresent=1)
    yy,xx=np.indices(SIZE[::-1])
    rows_out=[]
    guides=[]
    sampling=[]
    digits=[]
    for row in rows:
        name,_,z,mode,*_=row
        im=canvas(row)
        if name in ("SleeveR","SleeveL"):
            side=name[-1]
            a,b,c=(screen(j+side) for j in ("shoulder","elbow","wrist"))
            mask=half_plane(b,c-a,xx,yy)<0
            companion,reference,point="Forearm"+name,"elbow"+side,b
        elif name=="TorsoVest":
            point=screen("lumbar")
            mask=half_plane(point,screen("pelvis")-screen("chest"),xx,yy)<0
            companion,reference="WaistVest","lumbar"
        elif name=="SkirtUnder":
            point=screen("pelvis")
            mask=xx<point[0]
            companion,reference="SkirtUnderL","pelvis"
        elif name=="Neck":
            point=screen("neck")
            mask=half_plane(point,screen("chest")-screen("head"),xx,yy)<0
            companion,reference="NeckBase","neck"
        elif name in ("ShinR","ShinL","SockR","SockL"):
            side=name[-1]
            ankle,knee=(screen(j+side) for j in ("ankle","knee"))
            direction=(ankle-knee)/np.linalg.norm(ankle-knee)
            if name.startswith("Shin"):
                reference="knee"+side
                point=knee+direction*23
                mask=half_plane(point,direction,xx,yy)>0
                companion="KneeSkin"+side
            else:
                reference="ankle"+side
                point=ankle-direction*18
                mask=half_plane(point,direction,xx,yy)<0
                companion="AnkleSock"+side
        elif name.startswith("Head"):
            mask,point=head_face(row,xx,yy)
            companion,reference="HairShell"+name,"eyeR+eyeL"
        elif name.startswith("Hand"):
            mask,point=fingers(row,im,xx,yy,palms)
            hands,paths=split(name,im,mask)
            rows_out.append(save(row,hands[0],name,int(z)))
            sampling.append((name,*row[4:8]))
            side="L" if name=="HandL" else "R"
            for i,(finger,limit,part,path) in enumerate(zip(FINGERS,LIMITS,hands[1:],paths)):
                id="Finger"+finger+name
                digit_row=save(row,part,id,int(z)+1)
                digit_row[1]=("Hand" if i==0 else "Fingertip")+side
                rows_out.append(digit_row)
                sampling.append((id,*row[4:8]))
                base,mid,tip=path
                digits.append((id,"Param"+finger+"Bend"+side,side,limit,*base.round(5),*tip.round(5)))
                guides.append((name,id,digit_row[1],"wrist+"+finger,*base.round(3)))
            continue
        else:
            rows_out.append(row)
            continue
        a,b=partition(im,mask,5 if companion.startswith("ForearmSleeve") else 2)
        rows_out.append(save(row,a,name,int(z)))
        companion_row=save(row,b,companion,int(z)-1)
        if companion.startswith("ForearmSleeve"):
            companion_row[1]="Forearm"+name[-1]
        rows_out.append(companion_row)
        sampling.extend((cut,*row[4:8]) for cut in (name,companion))
        guides.append((name,companion,row[1],reference,*point.round(3)))
    with (PARTS/"layers.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows_out)
    with (PARTS/"bone-recut-sampling.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(sampling)
    with (PARTS/"individual-fingers.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(digits)
    with (VERIFY/"bone-recut-guides.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("main","companion","deformer","bone_reference","cut_x","cut_y"))
        writer.writerows(guides)
    neutral=Image.new("RGBA",SIZE)
    for row in sorted(rows_out,key=lambda r:int(r[2])):
        if visible_at_rest(row[0],row[3]):
            neutral.alpha_composite(canvas(row))
    neutral.save(VERIFY/"parts-neutral.png")


if __name__=="__main__":
    recut()
