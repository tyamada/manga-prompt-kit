"""Compare v109 to approved art and the fourteen timing-specific drawings."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parents[1]
sys.path.insert(0,str(DEV/"nagi-fullbody-phase-2-5/source"))
from compare_baseline import annotated_body, body_image, box_crop, exterior, foot, get_art, pair_measures

FPS = 30
BG = "#f4f6f8"
INK = "#17273a"
BODY = (55,31,572,936)
FACE = (209,35,442,326)
FACE_ART = (209,35,442,264)
NAMES = {"wave":"あいさつ","explain":"説明","bow":"お礼","shift":"左右の重心移動",
         "turncheck":"顔の左右往復"}
# Fixed comparison points used by the previous production reviews.
MAIN = {"wave":(8,29,46,51),"explain":(14,25,36,63),"bow":(13,24,37,58),"shift":(15,28,53,68)}
BODY_REGIONS = {
    "arm":(80,190,290,537), "hair_collar":(212,155,427,460),
    "skirt":(190,378,465,580), "shoes":(219,836,426,936),
}
HEAD_REGIONS = {"hair_outline":(217,43,427,213),"face_and_fringe":(265,90,382,181),
                "neck_collar":(270,173,383,248)}
DETAILS = {
    "wave":(117,211,273,431), "explain":(128,200,278,451),
    "bow":(201,146,447,436), "shift":(163,325,478,588), "turncheck":FACE,
}


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc",size)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def mask(image):
    # Estimate the neutral background from the outside columns so light
    # fabric still counts as foreground when it differs from the background.
    rgb=np.asarray(image,dtype=np.int16)
    border=np.concatenate((rgb[:,:12],rgb[:,-12:]),axis=1)
    background=np.median(border,axis=1).astype(np.int16)
    delta=np.abs(rgb-background[:,None,:]).max(axis=2)
    return delta>19


def stat(a,b,box):
    x0,y0,x1,y1=box
    area=np.s_[y0:y1,x0:x1]
    m1,m2=exterior(mask(a)),exterior(mask(b))
    report=pair_measures(m1,m2,box)
    interior=(m1&m2)[area]
    if interior.any():
        delta=np.abs(np.asarray(a)[area].astype(np.int16)-np.asarray(b)[area])
        report["shared_area_rgb_mae"]=round(float(delta[interior].mean()),2)
    return report


def pictures(art, current):
    a,b=exterior(mask(art)),exterior(mask(current))
    return art,current,annotated_body(art,current,a,b)


def board(items,title,box,height,dest):
    tile=round(height*(box[2]-box[0])/(box[3]-box[1]))
    width=3*(tile+10)+18
    stride=height+52
    page=Image.new("RGB",(2*width+14,72+stride*((len(items)+1)//2)+22),BG)
    pen=ImageDraw.Draw(page)
    pen.text((15,7),title,fill=INK,font=font(25))
    pen.text((16,40),"原画・v109・重ね合わせ　 青緑＝原画の輪郭　朱＝v109の輪郭",fill=INK,font=font(15))
    for i,(label,art,frame) in enumerate(items):
        left=14+(i%2)*width
        top=69+(i//2)*stride
        pen.text((left,top),label,fill=INK,font=font(17))
        for j,(image,caption) in enumerate(zip(pictures(art,frame),("原画","v109","重ね合わせ"),strict=True)):
            x=left+j*(tile+10)
            pen.text((x,top+23),caption,fill=INK,font=font(12))
            page.paste(box_crop(image,box,height),(x,top+43))
    pen.text((15,page.height-19),"瀬尾凪 / こまいろ日和 / CC BY 4.0",fill=INK,font=font(12))
    page.save(dest,quality=94,subsampling=0)


def timeline(rendered,index,dest):
    width=1280
    panel_x=147
    tile=104
    page=Image.new("RGB",(width,1058),BG)
    pen=ImageDraw.Draw(page)
    pen.text((14,8),"瀬尾凪 v109　全モーションの経過",fill=INK,font=font(25))
    for row,key in enumerate(NAMES):
        spec=index[key]
        times=np.linspace(0,spec["count"]-1,10).round().astype(int)
        y=55+195*row
        pen.text((10,y+61),NAMES[key],fill=INK,font=font(16))
        for i,k in enumerate(times):
            box=FACE if key=="turncheck" else BODY
            pic=box_crop(Image.fromarray(rendered[spec["start"]+k]),box,165)
            x=panel_x+i*tile
            width_limit=tile-8
            if pic.width>width_limit:
                pic.thumbnail((width_limit,165),Image.Resampling.LANCZOS)
            page.paste(pic,(x+(tile-pic.width)//2,y+9))
            pen.text((x+tile//2,y+167),f"{k/FPS:.2f}秒",anchor="ma",fill=INK,font=font(13))
    pen.text((15,1029),"瀬尾凪 / こまいろ日和 / CC BY 4.0",fill=INK,font=font(12))
    page.save(dest,quality=94,subsampling=0)


def motion_audit(raw,index,key):
    start=index[key]["start"]
    sequence=raw[start:start+index[key]["count"]]
    summary={"frames":len(sequence),"starts_ends_identical":bool(np.array_equal(sequence[0],sequence[-1]))}
    if key!="turncheck":
        # Measure shoe contact on the fixed floor. X shift may be part of the authored motion.
        shoe_anchors=np.asarray([[foot(mask(image),215,321),foot(mask(image),321,430)] for image in sequence])
        summary["max_foot_xy_delta_px"]=np.max(np.abs(shoe_anchors-shoe_anchors[0]),axis=0).tolist()
        summary["shoe_height_range_px"]=np.ptp(shoe_anchors[:,:,1],axis=0).tolist()
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render_work",type=Path)
    parser.add_argument("v86_registration_work",type=Path)
    args=parser.parse_args()
    work=args.render_work
    out=ROOT/"preview"
    out.mkdir(parents=True,exist_ok=True)
    cv2.setNumThreads(2)
    index=read(work/"frame-index.json")
    raw=np.memmap(work/"v109-art-audit.rgb",mode="r",dtype=np.uint8).reshape(-1,960,640,3)
    extra=read(DEV/"nagi-fullbody-new-art-v3-tracking-v85/motion-art/frames.json")["frames"]
    report={"fps":FPS,"camera_px":[640,960],
            "registration":{"body_v3":"fixed published PSD / Core canvas mapping",
                            "timed_art":"v86 registration on existing camera",
                            "direction_art":"crown/ribbon registration from the face art preparation"},
            "motions":{},"samples":[]}
    selected=[]
    for key,name in NAMES.items():
        spec=index[key]
        report["motions"][key]=motion_audit(raw,index,key)
        items=[]
        refs=[]
        if key!="turncheck":
            if key=="wave":
                refs.append(("待機原画　0.00秒",body_image("idle")[0],0,"v3", "idle"))
            for i,frame in enumerate(MAIN[key],1):
                art_id=f"{key}-{i:02}"
                refs.append((f"全身原画v3・{i:02}　{frame/FPS:.2f}秒",body_image(art_id)[0],
                             frame,"v3",art_id))
        for rec in (r for r in extra if r["key"]==key):
            frame=rec["frame"]
            registered=args.v86_registration_work/f"{key}-{frame:03}-registered.png"
            ref=Image.open(registered).convert("RGB")
            refs.append((f"時刻指定原画　{frame/FPS:.2f}秒",ref,frame,"timed",rec["illustration"]))
        refs.sort(key=lambda row:row[2])
        for text,art,frame,group,art_id in refs:
            current=Image.fromarray(raw[spec["start"]+frame])
            items.append((text,art,current))
            checks=HEAD_REGIONS if key=="turncheck" else BODY_REGIONS
            bbox=FACE if key=="turncheck" else BODY
            record={"motion":key,"time_s":round(frame/FPS,4),"frame":frame,
                    "art_group":group,"art":art_id,"silhouette":stat(art,current,bbox),
                    "regions":{label:stat(art,current,b) for label,b in checks.items()}}
            report["samples"].append(record)
            if group=="timed":
                selected.append((key,text,art,current))
        board(items,f"{name}　原画とv109",FACE if key=="turncheck" else BODY,286,out/f"{key}.jpg")

    angles=list(get_art())
    endpoints=[]
    for angle,a,_ in angles:
        if str(angle) not in index["angles"]:
            continue
        art=Image.fromarray(a)
        model=Image.fromarray(raw[index["angles"][str(angle)]])
        endpoints.append((f"顔の角度X {angle:+}°",art,model))
        report["samples"].append({"motion":"turncheck","angle_x_deg":angle,"art_group":"face-v2",
             "silhouette":stat(art,model,FACE_ART),"regions":{k:stat(art,model,b) for k,b in HEAD_REGIONS.items()}})
    board(endpoints,"顔向き原画v2　5方向の通常顔とv109",FACE_ART,230,out/"turn-directions.jpg")

    detail_pos={"wave":1,"explain":1,"bow":1,"shift":1,"turncheck":1}
    for key,name in NAMES.items():
        items=[(t,a,b) for k,t,a,b in selected if k==key]
        inquiry=[items[detail_pos[key]],items[-1]] if len(items)>2 else items
        board(inquiry,f"{name}　原画との差の拡大",DETAILS[key],270,out/f"{key}-detail.jpg")
    timeline(raw,index,out/"timeline.jpg")
    (out/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
