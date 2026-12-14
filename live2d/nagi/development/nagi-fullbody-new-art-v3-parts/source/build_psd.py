"""Build the v3 Nagi PSDs with separate visible art and occlusion fills."""
import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

W, H = 640, 1024
Y, X = np.indices((H,W),dtype=np.float32)
SIDES = ("R","L")
BENT_ELBOWS_R = {"explain-02": (226,366), "explain-03": (244,382), "explain-04": (233,369),
                 "wave-03": (220,346), "wave-04": (224,375)}
PALETTE = ["#8D66BA","#5280D3","#4183A8","#D6976A","#8CACAF","#6D9FA1",
           "#40AAA5","#73BB9D","#B29B53","#CEC878","#D66E7D","#B26E91"]


def ellipse(cx,cy,rx,ry):
    return ((X-cx)/rx)**2+((Y-cy)/ry)**2<=1


def dilate(mask, radius):
    return cv2.dilate(mask.astype(np.uint8),cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,(radius*2+1,radius*2+1)))>0


def close(mask,radius):
    return cv2.morphologyEx(mask.astype(np.uint8),cv2.MORPH_CLOSE,
                            np.ones((radius*2+1,radius*2+1),np.uint8))>0


def filled(mask):
    cs,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    result=np.zeros(mask.shape,np.uint8)
    cv2.drawContours(result,cs,-1,1,cv2.FILLED)
    return result>0


def axis(a,b):
    base=b-a
    length=max(1,np.linalg.norm(base))
    v=base/length
    x,y=X-a[0],Y-a[1]
    t=(x*v[0]+y*v[1])/length
    cross=-x*v[1]+y*v[0]
    distance=np.hypot(cross,(t-np.clip(t,0,1))*length)
    return t,cross,distance,v


def precise_arms(image, p, front, pose):
    r,g,b,a=image.astype(np.int16).transpose(2,0,1)
    skin=(r>145)&(r-g>12)&(g-b>6)&(a>150)
    cloth=(r>=113)&(g>=96)&(b>=r-13)&(a>80)&(~skin)
    neutral=front["hem_center"]
    n,labels,stats,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8))
    candidates=[i for i in range(1,n) if 300<stats[i,4]<4200 and stats[i,1]<555]
    chosen=set()
    arms={}
    points={}
    for sign,side in ((-1,"R"),(1,"L")):
        guess=np.asarray(p["Wrist"+side],dtype=np.float32)
        shoulder=np.asarray(p["Shoulder"+side],dtype=np.float32)+[-sign*7,12]
        elbow=np.asarray(p["Elbow"+side],dtype=np.float32)
        if side=="L" or guess[1]>425:
            elbow += [0,9]
        if side=="R" and pose in BENT_ELBOWS_R:
            elbow = np.asarray(BENT_ELBOWS_R[pose],dtype=np.float32)
        if not candidates:
            raise ValueError("Could not locate hand skin")
        def hand_distance(k):
            yy,xx=np.where(labels==k)
            penalty=1800 if (np.mean(xx)-neutral)*sign<12 else 0
            return float(np.percentile((xx-guess[0])**2+(yy-guess[1])**2,8)) + penalty
        hand_id=min((k for k in candidates if k not in chosen),key=hand_distance)
        chosen.add(hand_id)
        hand_seed=labels==hand_id
        hy,hx=np.where(hand_seed)
        hand_center=np.array([hx.mean(),hy.mean()])
        vector=hand_center-elbow
        direction=vector/max(1,np.linalg.norm(vector))
        distances=(hx-elbow[0])*direction[0]+(hy-elbow[1])*direction[1]
        contact=distances<=np.percentile(distances,9)
        wrist=np.array([np.median(hx[contact]),np.median(hy[contact])])-direction*2.4
        t0,c0,d0,_=axis(shoulder,elbow)
        t1,c1,d1,_=axis(elbow,wrist)
        end=(Y-wrist[1])*direction[1]+(X-wrist[0])*direction[0]
        touch=(Y-wrist[1])*(-direction[0])+(X-wrist[0])*direction[1]
        # Use the original connected hand, followed by its two-pixel outline.
        hand=filled(close(hand_seed,2))
        hand=(hand|dilate(hand,2))&(a>0)&(end>-8)
        hand &= ~(cloth & ~dilate(hand_seed,1))
        r0=32-8*np.clip(t0,0,1)
        r1=28-9*np.clip(t1,0,1)
        region0=(d0<r0)&(t0>-.32)&(t0<1.15)
        region1=(d1<r1)&(t1>-.15)&(end<1.8)
        # The inner shoulder seam sits a little inside the upper arm center.
        side_ok=(X-neutral)*sign > 24
        seed=cloth & (region0|region1) & side_ok
        sleeve=(seed|dilate(seed,2))&(region0|region1)&side_ok&(a>0)&(~hand)
        # The cuff is the narrow board just before the traced skin edge.
        cuff=sleeve&(end>=-21)&(end<3)&(abs(touch)<21)
        fore=sleeve&~cuff&((d1<d0)|(t0>=.98))
        upper=sleeve&~cuff&~fore
        for label,part in (("UpperSleeve",upper),("ForeSleeve",fore),("Cuff",cuff),("Hand",hand)):
            arms[label+"_"+side]=part
        points[side]={"shoulder":shoulder.tolist(),"elbow":elbow.tolist(),"wrist":wrist.tolist()}
    return arms,points


def seam_details(image,free,metric,p):
    r,g,b,a=image.astype(np.int16).transpose(2,0,1)
    skin=(r>143)&(r-g>10)&(g-b>5)
    dark=(r<126)&(g<138)&(b>r+1)
    center=(metric["head"]+metric["ribbon"][0])/2
    eye_y=(p["EyeR"][1]+p["EyeL"][1])/2
    # Original guide points are followed by the v3 posture; the face itself
    # stays in original canvas coordinates.
    eye_y=float(eye_y)
    mx,my=p["Mouth"]
    chin=min(my+24,metric["ribbon"][1]-26)
    neck_y=metric["ribbon"][1]-11
    crown=metric["top"]
    regs={}
    collar_y=metric["ribbon"][1]
    regs["Ribbon"] = dilate((g>r+17)&(b>r+8)&(r<132)&(abs(X-center)<48)&
                          (Y>collar_y-27)&(Y<collar_y+36),2)
    for side,sign in (("R",-1),("L",1)):
        regs["Collar_"+side]=(((X-center)*sign>=0)&(abs(X-center)<44)&
            (Y>collar_y-56)&(Y<collar_y+5-(abs(X-center)-12)*.27)&~dark&~skin)
        xx,ey=p["Eye"+side]
        ex=xx+(center-(p["EyeR"][0]+p["EyeL"][0])/2)*.40
        # The narrow zones carry all existing lash/pupil or brow pixels.
        hair_shade=(r<105)&(b-r>12)&(b-g>7)
        eye_field=ellipse(ex,ey+2,20,7)&(~skin|ellipse(ex,ey+2,16,4))
        regs["Eye_"+side]=eye_field & (~hair_shade | ellipse(ex,ey+3,13,4))
        regs["Brow_"+side]=ellipse(ex,ey-11,20,4)&(~skin)&((b-r<11)|(r>104))
        regs["Ear_"+side]=ellipse(center+sign*51,eye_y+10,11,20)&(skin|dilate(skin,2))
    regs["Mouth"]=ellipse(mx,my,14,5)&(skin|~dark)
    regs["Nose"]=ellipse(mx,my-14,7,10)&skin
    face_skim=filled(close(skin&(abs(X-center)<53)&(Y<chin+4)&(Y>crown+34),3))
    # Keep the visible face skin and its printed outline out of the hair mask.
    face=(free&(dilate(face_skim,2)|ellipse(center,eye_y+10,43,24)&(Y<chin))&
          (abs(X-center)<55)&(Y<chin)&(Y>crown+30)&(~dark|dilate(skin,2)))
    regs["FaceSkin"]=face
    regs["Neck"]=(abs(X-center)<26)&(Y>=chin-1)&(Y<=neck_y+5)&(skin|dilate(skin,2))
    # Front strands fall along the collar and the blouse. All other dark
    # pixels in the sides of the remaining upper silhouette belong to rear hair.
    fringe_color=(r<120)&(b>r+7)&(b>g+7)&(a>130)
    fringe_core=fringe_color&(abs(X-center)<58)&(Y<eye_y+16)
    _,labels,stats,_=cv2.connectedComponentsWithStats(fringe_core.astype(np.uint8))
    attached=np.unique(labels[(Y>crown+16)&(Y<crown+50)&(labels>0)])
    attached=attached[stats[attached,4]>45]
    fringe_ink=dilate(np.isin(labels,attached),3)&(~skin|(r<214))
    regs["FrontBangs"]=((Y>=crown+13)&(Y<eye_y+16)&(abs(X-center)<59)&
                        (((Y<eye_y-7)&(r<153)&~skin)|fringe_ink))
    for side,sign in (("R",-1),("L",1)):
        t=(X-center)*sign
        stop=min(metric["waist"]-22,eye_y+209)
        progress=np.clip((Y-eye_y)/max(1,stop-eye_y),0,1)
        inner=np.interp(progress,[0,.32,.63,1],[41,37,35,27])
        outer=np.interp(progress,[0,.32,.63,1],[59,57,60,58])
        regs["SideLock_"+side]=((t>inner)&(t<outer)&(Y>eye_y-8)&(Y<stop)&dilate(dark,2)&(r<168))
    regs["RearHair"]=(Y<metric["waist"]+89)&(dilate(dark,1)|(Y<eye_y-20))
    skirt_y=np.clip((Y-metric["waist"])/189,0,1)
    skirt_half_width=59+skirt_y*(metric["hem_width"]/2-53)
    regs["Skirt"]=((Y>=metric["waist"]-3)&(Y<=metric["hem"]+7)&dilate(dark,1)&
                   (abs(X-metric["hem_center"])<skirt_half_width+5))
    regs["LegsAndShoes"]=(Y>=metric["hem"]-2)
    return regs,center,eye_y,chin


def visible_masks(image,guides,metric,pose):
    owned=np.zeros((H,W),dtype=bool)
    opaque=image[...,3]>0
    arms,points=precise_arms(image,guides,metric,pose)
    regs,center,eye_y,chin=seam_details(image,opaque,metric,guides)
    result={}
    def take(name,mask):
        valid=mask&opaque&~owned
        owned[valid]=True
        result[name]=valid
    for side in SIDES:
        for label in ("Hand","Cuff","ForeSleeve","UpperSleeve"):
            key=label+"_"+side
            take(key,arms[key])
    # Reserve face features and collar before allocating hair.
    for k in ("Ribbon","Collar_R","Collar_L","FrontBangs","Eye_R","Eye_L","Brow_R","Brow_L",
              "Ear_R","Ear_L","Mouth","Nose","FaceSkin","Neck",
              "Skirt","LegsAndShoes","SideLock_R","SideLock_L","RearHair"):
        take(k,regs[k])
    take("Blouse",opaque)
    return result,points,(center,eye_y,chin)


def material_extension(image,known,default):
    if not known.any():
        return np.broadcast_to(default,(H,W,3)).astype(np.uint8)
    _,ids=cv2.distanceTransformWithLabels((~known).astype(np.uint8),cv2.DIST_L2,5,
                                          labelType=cv2.DIST_LABEL_PIXEL)
    palette=np.zeros((int(ids.max())+1,3),np.uint8)
    palette[ids[known]]=image[known,:3]
    nearest=palette[ids]
    return cv2.GaussianBlur(nearest,(9,9),0)


def flat_rgba(rgb,mask):
    out=np.zeros((H,W,4),np.uint8)
    out[mask,:3] = rgb[mask] if rgb.ndim==3 else rgb
    out[mask,3]=255
    return out


def paint_fills(image,masks,joints,face,metric,forehead):
    center,eye_y,chin=face
    # Reserve the fully opaque source area. Every added pixel stays hidden
    # under an opaque original pixel in the normal PSD composite.
    solid=cv2.erode((image[...,3]>=250).astype(np.uint8),np.ones((3,3),np.uint8))>0
    skin_mask=masks["FaceSkin"]|masks["Neck"]
    hair=masks["FrontBangs"]|masks["SideLock_R"]|masks["SideLock_L"]
    near_face=(ellipse(center,eye_y-8,50,60)&(Y<chin+11))&solid
    forehead_zone=hair&near_face
    tone=np.median(image[skin_mask&(Y>eye_y+8)&(Y<chin-2),:3],axis=0)
    if not np.isfinite(tone).all():
        tone=np.array([247,196,172])
    forehead_plate=np.zeros((H,W,3),np.float32)
    sample=cv2.resize(forehead,(109,108),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    sample=sample-np.median(sample.reshape(-1,3),axis=0)
    xx=int(round(center))-54
    yy=int(eye_y)-56
    forehead_plate[yy:yy+108,xx:xx+109]=sample
    skin_mix=np.clip(forehead_plate*.82+tone,0,255).astype(np.uint8)
    y_shade=np.clip((eye_y+34-Y)/52,0,1)*.45
    skin_base=material_extension(image,skin_mask&(image[...,0]>180),
                                 default=np.array([243,199,178]))
    skin_fill=np.rint(skin_mix*(.48+y_shade[...,None])+
                      skin_base*(.52-y_shade[...,None])).astype(np.uint8)
    fills={"ForeheadAndTemples_UnderHair":flat_rgba(skin_fill,forehead_zone)}
    shoulder_line=metric["ribbon"][1]-36+.28*abs(X-center)
    hair_cap=solid & hair & ~forehead_zone & (Y<shoulder_line)
    fills["Hairline_UnderBangs"]=flat_rgba(image[...,:3],hair_cap)
    base_shirt=masks["Blouse"]|masks["Collar_R"]|masks["Collar_L"]
    known_shirt=base_shirt & (image[...,0]>162)&(image[...,2]>image[...,0]-12)
    torso=(Y>=shoulder_line)&(Y<metric["waist"]+5)&(abs(X-metric["hem_center"])<78)
    cover=solid & hair & torso
    cloth_paint=material_extension(image,known_shirt,default=np.array([215,207,227]))
    collar=cover&(Y<metric["ribbon"][1]+5)&(abs(X-center)<47)
    fills["Collar_UnderLocks"]=flat_rgba(cloth_paint,collar)
    fills["Blouse_UnderLocks"]=flat_rgba(cloth_paint,cover&~collar)
    # Small skin support under all independent face features.
    features=solid & (masks["Eye_R"]|masks["Eye_L"]|masks["Brow_R"]|masks["Brow_L"]|
                      masks["Mouth"]|masks["Nose"])
    fills["Face_UnderFeatures"]=flat_rgba(material_extension(image,skin_mask&(image[...,0]>180),default=np.array([243,199,178])),features)
    for side in SIDES:
        p=joints[side]
        shoulder,elbow,wrist=(np.asarray(p[s]) for s in ("shoulder","elbow","wrist"))
        upper=masks["UpperSleeve_"+side]
        fore=masks["ForeSleeve_"+side]
        cuff=masks["Cuff_"+side]
        hand=masks["Hand_"+side]
        hand_rgb=image[hand&(image[...,0]>175),:3]
        base_skin=np.median(hand_rgb,axis=0) if len(hand_rgb)>20 else tone
        t0,c0,d0,_=axis(shoulder,elbow)
        t1,c1,d1,_=axis(elbow,wrist)
        arm_shadow0=np.clip((abs(c0)/16)**1.2,0,1)
        arm_shadow1=np.clip((abs(c1)/13)**1.2,0,1)
        rgb0=np.clip(base_skin-arm_shadow0[...,None]*[20,27,25],0,255).astype(np.uint8)
        rgb1=np.clip(base_skin-arm_shadow1[...,None]*[19,25,24],0,255).astype(np.uint8)
        ul=solid&(upper|fore)&(d0<16-4*np.clip(t0,0,1))&(t0>-.20)&(t0<1.10)
        fl=solid&(upper|fore|cuff)&(d1<13-5*np.clip(t1,0,1))&(t1>-.07)&(t1<1.02)
        fills["UpperArmSkin_UnderSleeve_"+side]=flat_rgba(rgb0,ul)
        fills["ForearmSkin_UnderSleeve_"+side]=flat_rgba(rgb1,fl&~ul)
        wrist_support=solid&cuff&(abs(c1)<9)&(t1>.87)
        fills["WristSkin_UnderCuff_"+side]=flat_rgba(rgb1,wrist_support)
        # These cloth continuations bridge the two actual cut edges. They
        # reside underneath the visible piece that normally covers the seam.
        cap0=solid&upper&ellipse(shoulder[0],shoulder[1],21,25)&dilate(base_shirt,15)
        cap1=solid&upper&dilate(fore,12)&ellipse(elbow[0],elbow[1],35,35)
        cuff_tab=solid&cuff&dilate(fore,9)
        fills["ShoulderBlouse_UnderSleeve_"+side]=flat_rgba(
            cloth_paint,cap0)
        fills["ForeSleeve_ElbowOverlap_"+side]=flat_rgba(
            material_extension(image,fore&(image[...,0]>125),default=np.array([214,206,225])),cap1)
        fills["ForeSleeve_CuffOverlap_"+side]=flat_rgba(
            material_extension(image,fore&(image[...,0]>125),default=np.array([214,206,225])),cuff_tab)
    return fills


def content(image,mask):
    layer=image.copy()
    layer[~mask]=0
    return layer


def add_layer(parent,label,rgba):
    im=Image.fromarray(rgba)
    bounds=im.getbbox()
    if bounds:
        layer=PixelLayer.frompil(im.crop(bounds),parent=parent,name=label,left=bounds[0],top=bounds[1])
        return layer
    return None


def alpha_flat(stack):
    result=Image.new("RGBA",(W,H))
    for layer in stack:
        result=Image.alpha_composite(result,Image.fromarray(layer))
    return result


def order_visible(masks):
    return [k for k in ("RearHair","LegsAndShoes","Skirt","Blouse",
         "Neck","FaceSkin","Ear_R","Ear_L","Brow_R","Brow_L","Eye_R","Eye_L","Nose","Mouth",
         "Collar_R","Collar_L","Ribbon","SideLock_R","SideLock_L","FrontBangs",
         "UpperSleeve_R","ForeSleeve_R","Cuff_R","Hand_R","UpperSleeve_L","ForeSleeve_L","Cuff_L","Hand_L") if k in masks]


def export_one(path,image,guides,metric,forehead):
    masks,points,face=visible_masks(image,guides,metric,path.stem)
    paints=paint_fills(image,masks,points,face,metric,forehead)
    psd=PSDImage.new("RGBA",(W,H))
    covered=np.logical_or.reduce([part[...,3]>0 for part in paints.values()])
    corrected=image.copy()
    corrected[covered,3]=255
    visible={label:content(corrected,masks[label]) for label in order_visible(masks)}
    all_layers=list(paints.items())+list(visible.items())
    for label,art in all_layers:
        add_layer(psd,label,art)
    psd.save(path)
    expected=corrected.copy()
    expected[expected[...,3]==0] = 0
    pure=np.asarray(alpha_flat([art for _,art in all_layers]))
    if not np.array_equal(pure,expected):
        raise ValueError(f"Normal stack composite differs from source: {path.stem}")
    decoded=PSDImage.open(path)
    actual=np.asarray(decoded.composite(force=True).convert("RGBA"))
    compared=np.abs(actual.astype(np.int16)-expected)
    delta=compared[expected[...,3]>0].max()
    if decoded.size!=(W,H) or delta>2:
        raise ValueError(f"PSD failed its readback: {path.stem}, max delta {delta}")
    source_delta=int(np.abs(actual.astype(np.int16)-image)[image[...,3]>0].max())
    if source_delta>5:
        raise ValueError(f"Default composite drifted from the source: {path.stem}, max delta {source_delta}")
    return masks,paints,visible,points,decoded,expected,int(delta),source_delta


def preview(destination,name,image,masks,paints,visible):
    width=330
    canvas=Image.new("RGB",(width*4,655),"#f4f6fa")
    d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",17)
    colors=Image.new("RGBA",(W,H))
    for i,name_layer in enumerate(visible):
        patch=Image.new("RGBA",(W,H),PALETTE[i%len(PALETTE)])
        patch.putalpha(Image.fromarray((masks[name_layer]*(image[...,3]>0)*255).astype(np.uint8)))
        colors=Image.alpha_composite(colors,patch)
    face_parts={"FrontBangs","SideLock_R","SideLock_L"}
    arm_parts={k for k in visible if k.startswith(("UpperSleeve","ForeSleeve","Cuff"))}
    no_hair=alpha_flat([*paints.values(),*[layer for k,layer in visible.items() if k not in face_parts]])
    without_cloth_tabs=[art for k,art in paints.items() if not k.startswith("ForeSleeve_")]
    no_sleeve=alpha_flat([*without_cloth_tabs,*[layer for k,layer in visible.items() if k not in face_parts|arm_parts]])
    views=[("通常表示",Image.fromarray(image)),("分割境界",colors),("前髪と毛束を非表示",no_hair),
           ("髪と袖を非表示",no_sleeve)]
    for i,(caption,art) in enumerate(views):
        detail=art.crop((104,46,522,613))
        detail.thumbnail((321,610),Image.Resampling.LANCZOS)
        canvas.paste(detail,(i*width+(width-detail.width)//2,37),detail)
        d.text((i*width+width//2,10),caption,font=font,fill="#263850",anchor="mt")
    canvas.save(destination,optimize=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("source","v1_guides","v3_measurements","forehead_reference","out"):
        ap.add_argument(name,type=Path)
    args=ap.parse_args()
    psd_dir=args.out/"psd"
    preview_dir=args.out/"preview"
    for d in (psd_dir,preview_dir):
        d.mkdir(parents=True,exist_ok=True)
    guide=json.loads(args.v1_guides.read_text(encoding="utf-8"))
    refs=json.loads(args.v3_measurements.read_text(encoding="utf-8"))
    ref=np.array(Image.open(args.forehead_reference).convert("RGB"))
    records={}
    for file in sorted(args.source.glob("*.png")):
        name=file.stem
        art=np.array(Image.open(file).convert("RGBA"))
        metric=refs["idle"] if name=="idle" else refs["poses"][name]["after"]
        masks,paints,visible,points,psd,expected,delta,source_delta=export_one(psd_dir/(name+".psd"),art,guide[name],metric,ref)
        if name in {"idle","wave-03","explain-03","bow-03","shift-02"}:
            preview(preview_dir/(name+".png"),name,expected,masks,paints,visible)
        records[name]={"source_sha256":hashlib.sha256(file.read_bytes()).hexdigest(),
                       "layers":[layer.name for layer in psd],
                       "default_composite_max_channel_delta":source_delta, "psd_readback_max_channel_delta":delta,"arm_pivots_px":points,
                       "hidden_patch_opacity_px":{k:int((v[...,3]>0).sum()) for k,v in paints.items()}}
        print(f"{name}: {len(psd)} layers, readback max delta {delta}",flush=True)
    (args.out/"verification.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
