"""Render the v5/v6 wave comparison with the same camera and inspect both edits."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT.parent
V5=DEV/"nagi-fullbody-new-art-v3-tracking-v5"
AUDIT=DEV/"nagi-fullbody-new-art-v3-tracking-v5-art-audit"
sys.path.insert(0,str(AUDIT))
import compare_originals as audit

tracking=audit.tracking
tracking.ROOT=ROOT
BG=audit.BG
label=audit.label
ROI=(22,147,362,548)
BODY=(20,30,488,945)


def crop(frame,box,size):
    im=frame if isinstance(frame,Image.Image) else Image.fromarray(frame)
    return im.crop(box).resize(size,Image.Resampling.LANCZOS)


def compare_frame(old,new,ref,out):
    at=29
    before,after=(Image.fromarray(stack[at]) for stack in (old,new))
    panel=Image.new("RGB",(1220,478),BG)
    draw=ImageDraw.Draw(panel)
    label(draw,18,8,"瀬尾凪　あいさつ 0.97秒　原画02との重ね合わせ",26)
    arm=(101,204,301,484)
    for i,(title,im) in enumerate((
       ("原画02",ref),("v5",before),("v6",after),("原画02＋v6",Image.blend(ref,after,.5))
    )):
        x=12+302*i
        label(draw,x+9,51,title,19)
        panel.paste(crop(im,arm,(282,395)),(x+2,77))
    panel.save(out/"wave-02-source-overlay.png",optimize=True)
    sheet=Image.new("RGB",(1122,512),BG)
    draw=ImageDraw.Draw(sheet)
    label(draw,16,7,"あいさつの戻り　2.00秒前後　袖口と手の輪郭",24)
    for i,at in enumerate((59,60,61)):
        x=120+i*331
        label(draw,x+12,48,f"{at/30:.2f}秒",18)
        for j,(stack,version) in enumerate(((old,"v5"),(new,"v6"))):
            y=80+203*j
            if i==0:
                label(draw,33,y+43,version,22)
            sheet.paste(crop(stack[at],(24,315,164,429),(235,191)),(x+15,y))
    sheet.save(out/"wave-return-hand-comparison.png",optimize=True)


def movie(old,new,out):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1320x680","-framerate","30","-i","-","-c:v","libx264","-crf","17",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(out/"wave-v5-v6-full-run.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
        for i,(before,after) in enumerate(zip(old,new,strict=True)):
            page=Image.new("RGB",(1320,680),BG)
            draw=ImageDraw.Draw(page)
            label(draw,18,8,f"瀬尾凪　あいさつ　{min(i,len(old)-1)/30:.2f}秒",28)
            stage=("原画02の手首・前腕" if 26<=i<=31 else "手の輪郭を確認" if 58<=i<=62 else "")
            if stage:
                label(draw,708,14,stage,21)
            for x,version,frame in ((15,"v5",before),(670,"v6",after)):
                label(draw,x+6,51,version,23)
                page.paste(crop(frame,BODY,(275,537)),(x,81))
                page.paste(crop(frame,ROI,(365,431)),(x+281,116))
            label(draw,18,646,"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
            enc.stdin.write(page.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Could not encode the wave comparison")


def checks(old,new,ref,mask,manifest,work):
    if not np.array_equal(old[0],old[-1]) or not np.array_equal(new[0],new[-1]):
        raise ValueError("The wave no longer returns to its starting idle frame")
    changed=[]
    for i,(a,b) in enumerate(zip(old,new,strict=True)):
        delta=np.max(abs(a.astype(np.int16)-b.astype(np.int16)),axis=2)
        if np.any(delta>4):
            changed.append(i)
    planned=set(range(12,45))|{60}
    if set(changed)!=planned:
        raise ValueError(f"Unexpected edited frames: {sorted(set(changed)^planned)}")
    a,b=(audit.model_mask(stack[29]) for stack in (old,new))
    record=tracking.read(work/"wave-v6-measurements.json")
    pose=next(sample for sample in record["arm_joints"] if sample["frame"]==29)
    points=np.asarray(pose["shoulder_elbow_wrist"])
    vector=points[2]-points[1]
    record.update({
        "core_changed_frames":changed,"wave_frame_count":len(new),
        "returns_to_idle":True,
        "reference_wrist_canvas_px":points[2].tolist(),
        "reference_forearm_angle_deg_screen_right_and_down":float(np.degrees(np.arctan2(vector[1],vector[0]))),
        "fixed_window_arm_outline_iou_pct":{
            "v5":audit.overlap(mask,a,(105,212,257,469)),
            "v6":audit.overlap(mask,b,(105,212,257,469)),
        },
    })
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=tracking.package(work)
    manifest=tracking.read(work/"manifest.json")
    rows=[tracking.row(ParamNagiTrackingFrame=cel) for cel in manifest["clips"]["wave"]]
    old=tracking.render(V5/"runtime",rows,work,work,args.cubism,"wave-v5")
    new=tracking.render(runtime,rows,work,work,args.cubism,"wave-v6")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    ref,mask=audit.body_image("wave-02")
    compare_frame(old,new,ref,out)
    tracking.dump(out/"wave-v6-verification.json",checks(old,new,ref,mask,manifest,work))
    if not args.quick:
        movie(old,new,out)


if __name__=="__main__":
    main()
