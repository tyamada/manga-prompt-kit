"""Register the 16 full-body keys and transfer local corrections to the v112 rig."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v86/source"))
from prepare_v86 import adjust_sprite, correction, region_mask, anchors, ease, previous
from compare_baseline import keys

SIZE = (640, 960)
BG = np.array([244,245,248], dtype=np.uint8)
BODY = {
    "wave-f008": ("wave", 8, "WaveJoined", {"sleeve": (153,190,291,424), "hair": (203,206,302,452)}),
    "wave-f036": ("wave", 36, "WaveJoined", {"sleeve": (89,189,278,402), "hand": (85,330,196,445), "hair": (181,242,290,461)}),
    "wave-f053": ("wave", 53, "WaveJoined", {"sleeve": (148,190,292,389), "hand": (118,193,207,310), "hair": (202,232,296,453)}),
    "explain-f025": ("explain", 25, "ExplainJoined", {"sleeve": (146,192,288,401), "hand": (118,254,205,361), "hair": (176,250,286,466)}),
    "bow-f037": ("bow", 37, "BowJoined", {"sleeve": (191,165,452,433), "hair": (187,146,451,457), "collar": (271,203,379,329), "ear": (262,116,380,194)}),
    "bow-f050": ("bow", 50, "BowJoined", {"sleeve": (191,165,452,433), "hair": (187,143,451,458), "collar": (269,191,386,321)}),
    "shift-f017": ("shift", 17, "Body", {"cuff-left": (178,385,258,502), "cuff-right": (380,383,458,502), "hand-left": (166,420,246,538), "hand-right": (387,422,469,538)}),
    "shift-f037": ("shift", 37, "Body", {"cuff-left": (164,389,255,501), "cuff-right": (378,382,466,508), "hand-left": (151,419,241,541), "hand-right": (384,422,473,538)}),
}
FACES = {"turn-f017": ("turncheck", 17), "turn-f064": ("turncheck", 64),
         "angle-minus12": ("angles", -12), "angle-plus12": ("angles", 12)}
FACE_PARTS = {"cheek-neck": (259,121,384,216), "fringe": (245,53,402,143),
              "rear-hair": (220,89,432,245), "collar": (271,171,380,247)}
EXPRESSIONS = {"thinking-100":2, "surprise-50":3, "mouth-100":12, "blink-both":14}
EXP_PARTS = {"brows": (270,103,374,140), "eyes": (267,119,376,162), "mouth": (297,155,350,194)}
CUT_KIND = {"sleeve":"cloth", "hair":"hair", "hand":"skin", "collar":"collar", "ear":"skin",
            "cheek-neck":"skin", "fringe":"hair", "rear-hair":"hair", "brows":"ink",
            "eyes":"features", "mouth":"features"}


def rgb(path):
    return np.array(Image.open(path).convert("RGB"))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, record):
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")


def mask_image(im):
    im = im.astype(np.float32)
    h,w = im.shape[:2]
    background = np.median(np.concatenate([im[:,:max(w//30,3)],im[:,-max(w//30,3):]],axis=1),axis=1)
    distance = np.max(np.abs(im-background[:,None]),axis=2)
    likely = np.uint8(distance > 29)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(likely)
    label = 1+np.argmax(stats[1:,cv2.CC_STAT_AREA])
    connected = cv2.dilate(np.uint8(labels==label),np.ones((9,9),np.uint8))
    alpha = ease((distance-9)/17)*connected
    solid = connected.astype(bool)&(distance>27)
    return alpha, solid


def landmarks(mask):
    y,x=np.where(mask)
    top,bottom=int(y.min()),int(y.max())
    band=max(3,round((bottom-top)*.066))
    low=mask[bottom-band:bottom+1]
    xx=np.flatnonzero(low.sum(axis=0)>1)
    pivot=(int(xx.min())+int(xx.max()))/2
    marks=[]
    for side in (xx[xx<pivot],xx[xx>=pivot]):
        region = np.where(low[:,side])[0]
        marks.append({"x":round(float(np.median(side)),2),"y":int(bottom-band+region.max())})
    return {"top":top,"bottom":bottom,"feet":marks,"foot_center":pivot,"height":bottom-top}


def transform(im,scale,tx,ty):
    return cv2.warpAffine(im, np.float32(((scale,0,tx),(0,scale,ty))), SIZE,
                          flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(map(int,BG)))


def register(source,idle,baseline,body_key):
    opacity,mask=mask_image(source)
    before=landmarks(mask)
    base=landmarks(mask_image(baseline)[1])
    # Keep the lowered crown of bows. Other drawings use the standing height.
    target_height=base["height"] if body_key=="bow" else idle["height"]
    scale=target_height/before["height"]
    tx=idle["foot_center"]-before["foot_center"]*scale
    ty=idle["bottom"]-before["bottom"]*scale
    flat=source*opacity[...,None]+BG*(1-opacity[...,None])
    art=transform(np.uint8(flat),scale,tx,ty)
    alpha=cv2.warpAffine(opacity,np.float32(((scale,0,tx),(0,scale,ty))),SIZE)
    after=landmarks(alpha>.55)
    report={"input_px":[source.shape[1],source.shape[0]],"input_anchors":before,
            "registered_anchors":after,"scale":round(scale,7),"xy_offset":[round(tx,3),round(ty,3)],
            "sole_delta_px":[after["feet"][i]["y"]-idle["feet"][i]["y"] for i in range(2)],
            "foot_x_delta_px":[round(after["feet"][i]["x"]-idle["feet"][i]["x"],2) for i in range(2)],
            "crown_delta_px":after["top"]-idle["top"]}
    return art, alpha, report


def selection(rgb, kind):
    red,green,blue=rgb.astype(np.int16).transpose(2,0,1)
    skin=(red-green>18)&(red-blue>24)
    hair=(blue-red>4)&(green<155)&(~skin)
    cloth=(red>132)&(blue>green-7)&(~skin)
    teal=(blue-red>18)&(green-red>13)
    if kind=="features":
        return np.ones_like(red,dtype=bool)
    return dict(skin=skin,hair=hair,cloth=cloth,collar=cloth|teal,ink=(green<145))[kind]


def cut_parts(dest, art, opacity, boxes):
    dest.mkdir(parents=True,exist_ok=True)
    support=np.zeros(art.shape[:2],np.float32)
    record={}
    for name,box in boxes.items():
        l,t,r,b=box
        rgb=art[t:b,l:r]
        kind=CUT_KIND.get(name,CUT_KIND.get(name.split("-")[0],"cloth"))
        semantic=selection(rgb,kind)
        alpha=opacity[t:b,l:r]*semantic
        if not np.any(alpha>.55):
            raise ValueError(f"Empty cutout: {dest.name}/{name}")
        local=np.dstack((rgb,np.uint8(np.rint(alpha*255))))
        Image.fromarray(local).save(dest/f"{name}.png",optimize=True)
        support[t:b,l:r]=np.maximum(support[t:b,l:r],alpha)
        record[name]={"xy":[l,t],"size":[r-l,b-t],"covered_pixels":int(np.count_nonzero(alpha>.55))}
    return support,record


def transfer(before,target,support,boxes):
    # Use the cutout pixels plus a few neighboring pixels for an antialiased seam.
    local=cv2.dilate(support,np.ones((9,9),np.uint8))
    local=cv2.GaussianBlur(local,(0,0),2)
    return correction(before,target,region_mask(list(boxes))*local)


def nudge_sprite(work, names, flow, shade, pose, radius, prefix, scale=1):
    changed=[]
    for name,x,y,order,*ids in names:
        if not name.startswith(prefix) or order!="100" or len(ids)!=1:
            continue
        distance=abs(int(ids[0])-pose)
        if distance>=radius:
            continue
        if prefix=="Body" and int(y)>=620:
            continue
        weight=float(ease(1-distance/radius))*scale
        adjust_sprite(work/f"{name}.png",int(x),int(y),flow,shade,weight,prefix=="Body")
        changed.append(name)
    return changed


def exact_replace(text, before, after, count=1):
    if text.count(before)!=count:
        raise ValueError(f"Cannot find Cubism key: {before}")
    return text.replace(before,after)


def patch_java(work,cuts):
    path=work/"TrackingModel.java"
    s=path.read_text(encoding="utf-8")
    s=s.replace("tracking-v112","tracking-v113").replace("追従 v112","追従 v113")
    # Each change is in a parameter-specific key. Closed lids keep their original
    # opacity gate, so the opposite eye and clipped iris still track independently.
    assert all(cuts[pose]["parts"][part]["covered_pixels"]>0 for pose,part in
               (("thinking-100","brows"),("surprise-50","eyes"),("mouth-100","mouth"),("blink-both","eyes")))
    s=exact_replace(s,"(y<0?.45f:.28f)*v.get(3)","(y<0?.62f:.39f)*v.get(3)")
    s=exact_replace(s,"(ink<0?.45f:.28f)*surprise","(ink<0?.62f:.39f)*surprise")
    s=exact_replace(s,"-6.9f+1.60f*halfToFull","-6.9f+.95f*halfToFull")
    s=exact_replace(s,"(screenLeft?2.2f:.70f)","(screenLeft?2.05f:.70f)")
    s=exact_replace(s,"-4.0f,1.15f,-.17f,-1.35f","-1.8f,1.12f,-.17f,-1.35f")
    s=exact_replace(s,"-6.85f,1.17f,-.16f,-1.25f","-5.8f,1.17f,-.16f,-1.25f")
    s=exact_replace(s,"if(bow==.72f)xy[i+1]-=6f*openNow;",
                    "if(bow==.72f)xy[i+1]-=6f*openNow;\n"
                    "                if(bow==0f)xy[i+1]+=(3.7f+1.1f*curved)*(1-fade(openNow/.18f));")
    s=exact_replace(s,":.11f+.94f*openness)",":.11f+.94f*openness+.20f*fade((openness-.55f)/.45f))")
    path.write_text(s,encoding="utf-8")


def main(base,raw_dir,art_dir,work,output):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    for file in base.iterdir():
        if file.is_file() and file.suffix in (".png",".csv",".java") and not file.name.startswith("texture_"):
            copyfile(file,work/file.name)
    output.mkdir(parents=True,exist_ok=True)
    (output/"registered").mkdir(exist_ok=True)
    index=read_json(raw_dir/"frame-index.json")
    raw=np.memmap(raw_dir/"v112-art-audit.rgb",mode="r",dtype=np.uint8).reshape(-1,960,640,3)
    inputs=np.loadtxt(raw_dir/"v112-art-audit.csv",delimiter=",")
    idle=landmarks(mask_image(raw[index["angles"]["0"]])[1])
    sprites=list(csv.reader((base/"sprites.csv").open()))
    angles=[(name,float(value)) for name,value in csv.reader((base/"turn-plates.csv").open())]
    results={}
    for id in (*BODY, *FACES, *EXPRESSIONS):
        if id in BODY:
            key,frame,prefix,boxes=BODY[id]
            i=index[key]["start"]+frame
        elif id in FACES:
            key,frame=FACES[id]
            i=index[key]["start"]+frame if key=="turncheck" else index["angles"][str(frame)]
            boxes=FACE_PARTS
        else:
            key="expression"
            i=index["expression_samples"]+EXPRESSIONS[id]
            boxes=EXP_PARTS
        before=raw[i]
        art,alpha,data=register(rgb(art_dir/"art"/f"{id}.png"),idle,before,key)
        # Save the full canvas and a separate alpha-preserving cutout per part.
        Image.fromarray(art).save(output/"registered"/f"{id}.png",optimize=True)
        support,parts=cut_parts(output/"parts"/id,art,alpha,boxes)
        data["parts"]=parts
        data["baseline_frame"]=i
        if id in BODY:
            flow,shade=transfer(before,art,support,boxes.values())
            data["cels"]=nudge_sprite(work,sprites,flow,shade,round(inputs[i,0]),6,prefix,.92)
            if not data["cels"]:
                raise RuntimeError(f"No body cels for {id}")
        elif id in FACES:
            # Do not bake the eyes, brows or mouth into the face plate.
            guard=1-region_mask([(256,94,390,188)])
            head_boxes=[boxes[name] for name in ("cheek-neck","fringe","rear-hair")]
            flow,shade=transfer(before,art,support*guard,head_boxes)
            angle=frame if key=="angles" else inputs[i,1]
            data["model_x"]=float(angle)
            data["cels"]=[]
            for name,k in angles:
                amount=float(ease(1-abs(k-angle)/3.25))*.48*float(ease(abs(k)/5))
                if amount<=.005:
                    continue
                for layer in ("TurnHead","TurnFringe"):
                    filename=f"{layer}{name}.png"
                    adjust_sprite(work/filename,(207-20)/.9375,39/.9375,flow,shade,amount,False)
                    data["cels"].append(filename)
            # The shirt and ribbon live in the common idle artwork. Keep the
            # fixed torso and retain independent facial controls.
        results[id]=data
    patch_java(work,results)
    write_json(output/"alignment.json",{"canvas_px":list(SIZE),"idle_anchors":idle,"keys":results})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","raw_dir","art_dir","work","output"):
        parser.add_argument(arg,type=Path)
    main(**vars(parser.parse_args()))
