"""Register the v2 Nagi art poses on the idle canvas, keeping intended articulation."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont

GROUPS = {"wave":"あいさつ","explain":"説明","bow":"お礼","shift":"左右の重心移動"}
INK = "#263550"
BG = (247,248,251)
W,H=640,1024
Y,X = np.indices((H,W),dtype=np.float32)
# Offsets in shared canvas pixels, relative to the idle waist.
SHIFT = (-4,-15,0,15)
BOW_WAIST = (389,390,393,391)
BOW_HEM_WIDTH = (182,180,179,181)


def smooth(a,b,x):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)


def rgba(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def silhouette(a):
    return (a[...,3]>132).astype(np.uint8)


def metric(a):
    mask=silhouette(a)
    yy,xx=np.where(mask)
    top,floor=int(yy.min()),int(yy.max())+1
    # Use the shoe centers low in the canvas, below the ankle.
    depth=max(12,round(.036*(floor-top)))
    footprint=mask[floor-depth:floor].sum(axis=0)
    group=np.flatnonzero(footprint>depth*.27)
    cut=np.argmax(np.diff(group))+1
    if min(cut,len(group)-cut)<4:
        raise ValueError("Could not measure two distinct feet")
    feet=[float(i.mean()) for i in np.split(group,[cut])]
    cx=np.mean(feet)
    r,g,b,al=a.astype(np.int16).transpose(2,0,1)
    center=(abs(X-cx)<.045*(floor-top))
    darkness=(r<115)&(g<115)&(b<155)&(b>r+2)&(al>128)
    dark_share=np.sum(darkness&center,axis=1)/np.maximum(1,center.sum(axis=1))
    valid=np.flatnonzero((dark_share>.60)&(Y[:,0]>top+.275*(floor-top))&(Y[:,0]<top+.718*(floor-top)))
    runs=np.split(valid,np.flatnonzero(np.diff(valid)>3)+1)
    main=max(runs,key=len)
    waist,hem=int(main[0]),int(main[-1])+1

    ribbon=(g>r+18)&(b>r+10)&(r<125)&(Y>150)&(Y<360)&(al>160)&(abs(X-cx)<68)
    ry,rx=np.where(ribbon)
    head=[]
    for y in range(top+30,top+84):
        x=np.flatnonzero(al[y]>170)
        if len(x):
            head.append((int(x[0])+int(x[-1]))/2)
    skirt_x=np.where((al>160)&(r<120)&(b>r+2)&(Y>=hem-18)&(Y<hem-12)&(abs(X-cx)<137))[1]
    lo,hi=np.percentile(skirt_x,[2,98])
    return {"top":top,"floor":floor,"feet":feet,"waist":waist,"hem":hem,
            "head":float(np.median(head)),"ribbon":[float(np.median(rx)),float(np.median(ry))],
            "hem_center":float((lo+hi)/2),"hem_width":float(hi-lo)}


def goals(name,base,source):
    group,step=name.split("-")
    i=int(step)-1
    lateral=SHIFT[i] if group=="shift" else 0
    waist=BOW_WAIST[i] if group=="bow" else base["waist"]
    if group=="bow":
        # Keep the lowering of the crown and the collar in the published drawing.
        # Preserve slight garment foreshortening around the deepest point.
        top=source["top"]
        ribbon_y=source["ribbon"][1]
        width=BOW_HEM_WIDTH[i]
    else:
        top=base["top"]
        ribbon_y=base["ribbon"][1]-(1 if group=="shift" and i in (1,3) else 0)
        width=base["hem_width"]
    return {"top":top,"floor":base["floor"],"feet":base["feet"],"head":base["head"]+lateral,
            "ribbon":[base["ribbon"][0]+lateral,ribbon_y],"waist":waist,"hem":waist+189,
            "hem_center":base["hem_center"]+lateral,"hem_width":width}


def warp(a,source,target,group):
    body_center=target["hem_center"]
    knots=[0,target["top"],target["top"]+116,int(target["ribbon"][1]),target["waist"],
           target["hem"],675,775,911,target["floor"],H-1]
    original=[0,source["top"],source["top"]+116,int(source["ribbon"][1]),source["waist"],
              source["hem"],675,775,911,source["floor"],H-1]
    dh=np.interp(Y[:,0],knots,np.array(original)-knots)[:,None]
    # Preserve the active arm's silhouette and hand path beyond the torso.
    # The offset drops gradually across the upper sleeve, not at a cut.
    arm_weight=smooth(body_center-116,body_center-64,X) if group in {"wave","explain"} else 1
    arm_range=smooth(150,236,Y)*(1-smooth(433,504,Y))
    local_y=Y+dh*(1-arm_range*(1-arm_weight))
    face_delta=source["head"]-target["head"]
    collar_delta=source["ribbon"][0]-target["ribbon"][0]
    skirt_delta=source["hem_center"]-target["hem_center"]
    positions=[0,target["top"]+115,target["ribbon"][1],target["waist"],target["hem"],700,790]
    sway=np.interp(Y[:,0],positions,[face_delta,face_delta,collar_delta,skirt_delta,skirt_delta,0,0])[:,None]
    sway=sway*(1-arm_range*(1-arm_weight))
    waist_to_hem=smooth(target["waist"]+13,target["hem"]-24,Y)*(1-smooth(target["hem"]+2,target["hem"]+55,Y))
    side=abs(X-body_center)
    width_weight=(1-smooth(95,129,side))*waist_to_hem
    width=source["hem_width"]/target["hem_width"]
    shoe_delta=(np.array(source["feet"])-target["feet"])
    left_right=smooth(307,332,X)
    leg_dx=(shoe_delta[0]*(1-left_right)+shoe_delta[1]*left_right)*smooth(725,902,Y)
    local_x=X+sway+(X-body_center)*(width-1)*width_weight+leg_dx
    return resample(a,local_x,local_y)


def premultiply(a):
    f=a.astype(np.float32)
    f[...,:3]*=f[...,3:4]/255
    return f


def restore_alpha(f):
    amount=np.clip(f[...,3:4],0,255)
    rgb=np.divide(f[...,:3]*255,amount,out=np.zeros_like(f[...,:3]),where=amount>1)
    return np.rint(np.clip(np.concatenate((rgb,amount),axis=2),0,255)).astype(np.uint8)


def resample(a,x,y):
    return restore_alpha(cv2.remap(premultiply(a),x.astype(np.float32),y.astype(np.float32),cv2.INTER_CUBIC))


def planted_shoes(a,idle):
    # Use the neutral shoes at the last visible segment of the shins.
    # Feather inside the solid sock area to keep the socks continuous.
    weight=smooth(903,929,Y)[...,None]
    return restore_alpha(premultiply(a)*(1-weight)+premultiply(idle)*weight)


def correct(a,idle,source,target,group):
    warped=warp(a,source,target,group)
    return planted_shoes(warped,idle)


def contours(a):
    mask=silhouette(a)
    return (mask>0)&(cv2.erode(mask,np.ones((3,3),np.uint8))==0)


def interior(a):
    mask=cv2.erode(silhouette(a),np.ones((7,7),np.uint8))
    gray=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2GRAY)
    return (cv2.Canny(gray,58,140)>0)&(mask>0)


def overlay(idle,pose):
    canvas=np.zeros((H,W,3),dtype=np.uint8)+248
    base,other=contours(idle),contours(pose)
    base_detail,other_detail=interior(idle),interior(pose)
    canvas[base_detail]=[144,182,209]
    canvas[other_detail]=[206,149,171]
    canvas[base]=[27,104,154]
    canvas[other]=[182,49,98]
    canvas[(base_detail&other_detail)|(base&other)]=[106,60,147]
    return Image.fromarray(canvas)


def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",n)


def group_board(family,idle,old,new,report,path):
    title=GROUPS[family]
    canvas=Image.new("RGB",(1220,1505),BG)
    draw=ImageDraw.Draw(canvas)
    draw.text((610,13),f"瀬尾凪 | {title}の作画合わせ",font=font(25),fill=INK,anchor="mt")
    draw.text((610,44),"各姿勢の順に v2、v3、待機との輪郭比較を表示",font=font(16),fill=INK,anchor="mt")
    crop=(112,12,528,998)
    for i in range(4):
        k=f"{family}-{i+1:02}"
        xx=(i%2)*610
        yy=85+(i//2)*700
        draw.text((xx+305,yy),f"{i+1:02} の姿勢",font=font(19),fill=INK,anchor="mt")
        panels=[
            ("v2 修正前",Image.fromarray(old[k])),
            ("v3 修正後",Image.fromarray(new[k])),
            ("待機 / v3",overlay(idle,new[k])),
        ]
        for j,(label,panel) in enumerate(panels):
            x=xx+203*j
            # Source and destination preserve aspect ratio.
            pic=panel.crop(crop).resize((198,469),Image.Resampling.LANCZOS)
            y=yy+32
            canvas.paste(pic,(x+2,y),pic if pic.mode=="RGBA" else None)
            draw.text((x+101,y+477),label,font=font(16),fill=INK,anchor="mt")
        detail=(252,120,390,428) if family=="bow" else (248,105,392,428)
        # An enlarged lining/neck/collar view fits below each full-body pair.
        for j,img in enumerate((old[k],new[k])):
            panel=Image.fromarray(img).crop(detail)
            panel.thumbnail((95,142),Image.Resampling.LANCZOS)
            canvas.paste(panel,(xx+55+j*203,yy+532),panel)
        info=report[k]["after"]
        x=xx+507
        draw.text((x,yy+551),f"裾中心 X {info['hem_center']:.1f}",font=font(14),fill=INK,anchor="mt")
        draw.text((x,yy+579),f"靴底 Y {info['floor']}",font=font(14),fill=INK,anchor="mt")
    canvas.save(path,optimize=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("out",type=Path)
    p=parser.parse_args()
    preview=p.out/"preview"
    overlays=p.out/"overlays"
    art=p.out/"art"
    for d in (preview,overlays,art):
        d.mkdir(parents=True,exist_ok=True)
    idle=rgba(p.source/"idle.png")
    base=metric(idle)
    report={}
    Image.fromarray(idle).save(art/"idle.png",optimize=True)
    before,after={},{}
    for path in sorted(p.source.glob("*-*.png")):
        name=path.stem
        group=name.split("-")[0]
        image=rgba(path)
        recorded=metric(image)
        aim=goals(name,base,recorded)
        fixed=correct(image,idle,recorded,aim,group)
        result=metric(fixed)
        Image.fromarray(fixed).save(art/path.name,optimize=True)
        report[name]={"before":recorded,"target":aim,"after":result}
        before[name],after[name]=image,fixed
        # Two contours use one common pixel coordinate system with the feet.
        board=Image.new("RGB",(W*2,H+46),BG)
        d=ImageDraw.Draw(board)
        for i,(heading,image) in enumerate((("待機 / v2",image),("待機 / v3",fixed))):
            board.paste(overlay(idle,image),(W*i,46))
            d.text((W*(i+.5),11),heading,font=font(20),fill=INK,anchor="mt")
        board.save(overlays/path.name,optimize=True)
        print(name, f"collar {recorded['ribbon'][1]:.0f}->{result['ribbon'][1]:.0f}",
              f"waist {recorded['waist']}->{result['waist']}",f"length {result['hem']-result['waist']}",
              f"X {recorded['hem_center']:.1f}->{result['hem_center']:.1f}",
              f"width {recorded['hem_width']:.1f}->{result['hem_width']:.1f}",flush=True)
    for family in GROUPS:
        group_board(family,idle,before,after,report,preview/f"{family}-before-after.png")
    (p.out/"measurements.json").write_text(json.dumps({
        "canvas_px":[W,H],"source":"nagi-fullbody-new-art-v2/art","idle":base,"poses":report,
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
