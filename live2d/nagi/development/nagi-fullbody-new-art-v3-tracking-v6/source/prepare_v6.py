"""Replace the wave arm around the second drawing and clean the returning hand."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT.parent
V5=DEV/"nagi-fullbody-new-art-v3-tracking-v5"
PARTS=DEV/"nagi-fullbody-new-art-v3-parts"
ART=DEV/"nagi-fullbody-new-art-v3"/"art"
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-explain-rig-v9"/"source"))
from prepare_explain import paint, mix_shape, relative_mapping, distal_map, layer_images
from prepare_explain import UPPER, FORE, CUFF_HAND, smooth, basis, sleeve_underpaint, clean_sleeve

W,H=640,1024
Y,X=np.indices((H,W),dtype=np.float32)
KEY_FRAMES=(11,29,45)
RETURN=(58,62)

@dataclass
class Arm:
    upper: object
    fore: object
    hand: object
    joints: np.ndarray
    tip: np.ndarray


def body_cel(work,rows,cell):
    im=Image.new("RGBA",(W,H))
    for name,x,y,order,*ids in rows:
        if order=="100" and str(cell) in ids:
            im.alpha_composite(Image.open(work/(name+".png")).convert("RGBA"),(int(x),int(y)))
    return np.array(im)


def masked(img,matte):
    result=img.copy()
    result[...,3]=np.uint8(np.rint(result[...,3]*np.clip(matte,0,1)))
    return result


def projected(xy,origin,axis):
    return (xy[0]-origin[0])*axis[0]+(xy[1]-origin[1])*axis[1]


def shape_tip(img,wrist):
    yy,xx=np.where(img[...,3]>145)
    samples=np.stack((xx,yy),axis=1)
    radius=np.linalg.norm(samples-wrist,axis=1)
    return samples[radius>=np.quantile(radius,.84)].mean(axis=0)


def face_exterior_hand(img,box):
    x0,y0,x1,y1=box
    roi=img[y0:y1,x0:x1]
    r,g,b=roi[...,:3].astype(np.int16).transpose(2,0,1)
    skin=(r>154)&(r-g>19)&(g-b>3)&(roi[...,3]>140)
    count,labels,stats,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8))
    if count<2:
        raise ValueError("Could not isolate the original hand")
    body=(labels==1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))).astype(np.uint8)
    body=cv2.dilate(body,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    result=np.zeros(img.shape[:2],np.float32)
    result[y0:y1,x0:x1]=body
    return masked(img,result)


def arm_from_frame(img,kind):
    if kind=="start":
        joints=np.array([(253,252),(200,382),(142,501)],np.float32)
        rows=(205,238,272,310,350,380,420,465,500,552,595)
        bounds=(259,276,274,263,247,235,215,184,165,150,136)
        wrist_band=5
    else:
        joints=np.array([(257,248),(215,348),(195,266)],np.float32)
        rows=(165,210,249,266,290,313,335,349,362,390)
        bounds=(255,257,274,265,263,254,249,248,237,226)
        wrist_band=7
    bound=np.interp(np.arange(H),rows,bounds)[:,None]
    alpha=smooth((bound-X)/7)*smooth((Y-155)/8)*(1-smooth((Y-575)/11))
    actor=masked(img,alpha)
    _,axis,_=basis(joints[-1]-joints[-2])
    along=projected((X,Y),joints[-1],axis)
    if kind=="raised":
        # At the raised pose, the palm sits above a painted, curved cuff.
        along=np.maximum(along,262-Y)
    distal=smooth((along+wrist_band)/(wrist_band+2))
    upper_fraction=1-smooth((Y-(joints[1,1]-23))/34)
    if kind=="raised":
        upper_fraction=smooth((X-224)/23)*smooth((Y-242)/18)*(1-smooth((Y-328)/24))
    fore_fraction=1-upper_fraction
    garment=clean_sleeve(masked(actor,1-distal))
    upper=paint(masked(garment,upper_fraction))
    fore=paint(masked(garment,fore_fraction))
    combined=face_exterior_hand(img,(78,486,171,575) if kind=="start" else (127,180,237,277))
    return Arm(upper,fore,paint(combined),joints,shape_tip(combined,joints[-1]))


def layers_for(name):
    return {layer.name:layer for layer in PSDImage.open(PARTS/"psd"/f"{name}.psd")}


def arm_from_drawing():
    layers=layers_for("wave-02")
    ref=np.array(Image.open(ART/"wave-02.png").convert("RGBA"))
    guide=json.loads((PARTS/"verification.json").read_text(encoding="utf-8"))["wave-02"]["arm_pivots_px"]["R"]
    joints=np.array([guide[k] for k in ("shoulder","elbow","wrist")],np.float32)
    upper=layer_images(layers,UPPER)
    fore=layer_images(layers,FORE)
    hand=layer_images(layers,CUFF_HAND)
    return Arm(paint(upper),paint(fore),paint(hand),joints,shape_tip(hand,joints[-1])),ref


def clean_backing():
    layers=PSDImage.open(PARTS/"psd"/"wave-02.psd")
    arm_names=set(UPPER+FORE+CUFF_HAND+("UpperArmSkin_UnderSleeve_R","ForearmSkin_UnderSleeve_R",
                                       "ShoulderBlouse_UnderSleeve_R"))
    plate=Image.new("RGBA",(W,H))
    for layer in layers:
        if layer.is_visible() and layer.name not in arm_names:
            plate.alpha_composite(layer.topil().convert("RGBA"),(layer.left,layer.top))
    return np.array(plate)


def arc(start,end,amount,outward):
    u=float(smooth(amount))
    joints=(1-u)*start.joints+u*end.joints
    a,b=start.joints[-1]-start.joints[-2],end.joints[-1]-end.joints[-2]
    alpha,beta=np.arctan2(a[1],a[0]),np.arctan2(b[1],b[0])
    turn=(beta-alpha+np.pi)%(2*np.pi)-np.pi
    if outward and turn<0:
        turn+=2*np.pi
    angle=alpha+u*turn
    length=(1-u)*np.linalg.norm(a)+u*np.linalg.norm(b)
    joints[-1]=joints[-2]+length*np.array([np.cos(angle),np.sin(angle)])
    return joints,u,angle,alpha,beta


def hand_tip(a,b,joints,u,forearm_angle,aa,ab):
    va,vb=a.tip-a.joints[-1],b.tip-b.joints[-1]
    ang_a,ang_b=np.arctan2(va[1],va[0])-aa,np.arctan2(vb[1],vb[0])-ab
    turn=(ang_b-ang_a+np.pi)%(2*np.pi)-np.pi
    theta=forearm_angle+ang_a+u*turn
    length=(1-u)*np.linalg.norm(va)+u*np.linalg.norm(vb)
    return joints[-1]+length*np.array([np.cos(theta),np.sin(theta)])


def repaint_arm(from_arm,to_arm,progress,backing,outward):
    joints,u,angle,aa,ab=arc(from_arm,to_arm,progress,outward)
    tip=hand_tip(from_arm,to_arm,joints,u,angle,aa,ab)
    wrist=joints[-1]
    up=mix_shape(from_arm.upper,to_arm.upper,relative_mapping(from_arm.joints,joints,0),
                 relative_mapping(to_arm.joints,joints,0),u,exact_colors=True)
    fore=mix_shape(from_arm.fore,to_arm.fore,relative_mapping(from_arm.joints,joints,1),
                   relative_mapping(to_arm.joints,joints,1),u,exact_colors=True)
    hand=mix_shape(from_arm.hand,to_arm.hand,distal_map(from_arm.joints[-1],from_arm.tip,wrist,tip,False),
                   distal_map(to_arm.joints[-1],to_arm.tip,wrist,tip,False),u,exact_colors=True)
    plate=Image.fromarray(backing.copy())
    for layer in (sleeve_underpaint(joints),up,fore,hand):
        plate.alpha_composite(layer)
    rgba=np.array(plate)
    mask=(rgba[...,3]>96).astype(np.uint8)
    count,labels,stats,_=cv2.connectedComponentsWithStats(mask)
    for index in range(1,count):
        if stats[index,cv2.CC_STAT_AREA]<28:
            rgba[...,3][labels==index]=0
    return rgba,joints


def zone():
    # The replacement touches only the character's screen-left arm and
    # its continuation into the shoulder, below the face.
    limits=np.interp(np.arange(H),(148,212,229,247,278,305,340,365,395,428,475,570),
                     (242,242,240,246,261,261,251,250,261,268,269,269))[:,None]
    return smooth((limits+10-X)/16)*smooth((Y-148)/13)*(1-smooth((Y-552)/22))


def combine(original,fixed,amount):
    a,b=original.astype(np.float32)/255,fixed.astype(np.float32)/255
    u=np.asarray(amount,dtype=np.float32)[...,None]
    alpha=a[...,3:4]*(1-u)+b[...,3:4]*u
    rgb=(a[...,:3]*a[...,3:4]*(1-u)+b[...,:3]*b[...,3:4]*u)/np.maximum(alpha,1/255)
    return np.uint8(np.rint(np.clip(np.concatenate((rgb,alpha),axis=2),0,1)*255))


def single_hand(img,wrist,tip):
    length,along,side=basis(tip-wrist)
    t=projected((X,Y),wrist,along)
    h=abs(projected((X,Y),wrist,side))
    return masked(img,smooth((t+4)/3)*(1-smooth((h-44)/8))*(1-smooth((t-length-18)/8)))


def repair_return(scenes):
    poses=((np.array([108.,342.]),np.array([48.,343.])),
           (np.array([90.,408.]),np.array([38.,437.])))
    hands=[paint(single_hand(scenes[frame],wrist,tip)) for frame,(wrist,tip) in zip(RETURN,poses,strict=True)]
    targets={60:((101.,390.),(35.,406.),.76)}
    results={}
    for n,(wrist,tip,u) in targets.items():
        wrist,tip=np.array(wrist),np.array(tip)
        maps=[distal_map(w,t,wrist,tip,False) for w,t in poses]
        hand=mix_shape(*hands,*maps,u,exact_colors=True)
        canvas=scenes[n].copy()
        _,axis,_=basis(tip-wrist)
        dist=projected((X,Y),wrist,axis)
        cut=smooth((dist+2.8)/2.8)*smooth((Y-305)/8)*(1-smooth((Y-467)/12))
        canvas=masked(canvas,1-cut)
        layer=Image.fromarray(canvas)
        layer.alpha_composite(hand)
        results[n]=np.array(layer)
    return results


def save_bands(work,rows,modified):
    # Replace only the upper two bands for the affected exposures. The rest
    # of the sprite IDs and all four motion tracks keep their original timing.
    changed={str(cell) for cell in modified}
    kept=[]
    for name,x,y,order,*ids in rows:
        if order=="100" and int(y)<646:
            ids=[cell for cell in ids if cell not in changed]
        if ids:
            kept.append((name,x,y,order,*ids))
    for cell,arr in modified.items():
        for index,(a,b) in enumerate(((0,357),(357,646))):
            img=Image.fromarray(arr[a:b])
            box=img.getbbox()
            if box is None:
                continue
            name=f"WaveArmV6_{cell:03d}_{index}"
            img.crop(box).save(work/f"{name}.png")
            kept.append((name,box[0],box[1]+a,100,cell))
    with (work/"sprites.csv").open("w",encoding="ascii",newline="") as out:
        csv.writer(out).writerows(kept)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v5_work",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    work=args.work
    subprocess.run([sys.executable,str(V5/"source"/"prepare_v5.py"),str(args.v5_work),str(work)],check=True)
    java=work/"TrackingModel.java"
    code=java.read_text(encoding="utf-8").replace('tracking-v5";','tracking-v6";').replace("表情・追従 v5","表情・追従 v6")
    java.write_text(code,encoding="utf-8")
    manifest=json.loads((work/"manifest.json").read_text())
    rows=list(csv.reader((work/"sprites.csv").read_text(encoding="ascii").splitlines()))
    ids=manifest["clips"]["wave"]
    edited=range(KEY_FRAMES[0]+1,KEY_FRAMES[-1])
    scenes={n:body_cel(work,rows,ids[n]) for n in (*KEY_FRAMES,*edited,*range(58,63))}
    start=arm_from_frame(scenes[KEY_FRAMES[0]],"start")
    end=arm_from_frame(scenes[KEY_FRAMES[-1]],"raised")
    target,ref=arm_from_drawing()
    backing=clean_backing()
    # The raised v5 arm exposes the original waist and long side lock.
    # Use only pixels below that elbow to repair the cutout under the new move.
    backing=combine(backing,scenes[KEY_FRAMES[-1]],smooth((Y-367)/15))
    hair_region=smooth((X-184)/9)*(1-smooth((X-252)/8))*smooth((Y-338)/13)*(1-smooth((Y-385)/12))
    tuck=cv2.remap(scenes[45],X,(Y+18*(1-smooth((Y-358)/33))).astype(np.float32),
                   cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    r,g,b=tuck[...,:3].astype(np.int16).transpose(2,0,1)
    brown_free=(b>r+7)&(r<110)
    can_fill=hair_region*brown_free*(tuck[...,3].astype(np.float32)/255)*(1-backing[...,3]/255)
    tuck[...,3]=np.where(brown_free,tuck[...,3],0)
    plate=Image.fromarray(backing)
    plate.alpha_composite(Image.fromarray(masked(tuck,can_fill)))
    backing=np.array(plate)
    multiply=zone()
    modified={}
    report=[]
    a,b,c=KEY_FRAMES
    for n in edited:
        left=n<=b
        progress=(n-a)/(b-a) if left else (n-b)/(c-b)
        drawn,joints=repaint_arm(start if left else target,target if left else end,progress,backing,not left)
        if n==b:
            drawn=ref
            joints=target.joints
        # Composite one version of the arm throughout the edited interval.
        modified[ids[n]]=combine(scenes[n],drawn,multiply)
        report.append({"frame":n,"seconds":n/30,"shoulder_elbow_wrist":joints.tolist()})
    for n,scene in repair_return(scenes).items():
        modified[ids[n]]=scene
    if any(cell in ids[:a+1]+ids[c:58]+ids[62:] for cell in modified):
        raise ValueError("A modified frame shares an exposure outside the wave correction")
    save_bands(work,rows,modified)
    (work/"wave-v6-measurements.json").write_text(json.dumps(
        {"key_frames":KEY_FRAMES,"arm_joints":report,"return_frames":[60]},indent=2)+"\n")


if __name__=="__main__":
    main()
