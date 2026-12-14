"""Verify the preserved ear reveal and render a fixed-camera v3/v4 comparison."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT.parent
V3=DEV/"nagi-fullbody-new-art-v3-tracking-v3"
AUDIT=DEV/"nagi-fullbody-new-art-v3-tracking-v2-angle-audit"
sys.path.insert(0,str(AUDIT))
import compare_angles as audit

def load_source(name,path):
    definition=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(definition)
    definition.loader.exec_module(module)
    return module

v3=load_source("v3_rig_verification",V3/"source"/"verify_tracking.py")
ear=load_source("v3_ear_verification",V3/"source"/"compare_five_angles.py")
tracking=v3.tracking
tracking.ROOT=ROOT
LABEL=v3.LABEL
BG=v3.BG

# Updated from pixel measurements of the v4 Core output at the same five markers.
CONTOURS={
 -16: ((276,165),(333,165),(281,175),(323,175),(297,190)),
 -8: ((287,165),(347,165),(295,175),(338,175),(317,190)),
 0: ((292,165),(352,165),(301,175),(343,175),(322,190)),
 8: ((293,165),(353,165),(302,175),(344,175),(325,190)),
 16: ((309,165),(372,165),(323,175),(367,175),(352,190)),
}

def choose_ear_view(root,work,cubism):
    ear.ROOT=root
    samples=ear.measure_ear_reveal(work,cubism)
    with (work/"ear-reveal.rgb").open("rb") as src:
        digest=hashlib.file_digest(src,"sha256").hexdigest()
    return samples,digest


def compare_ears(work,cubism):
    before,old=choose_ear_view(V3,work,cubism)
    after,new=choose_ear_view(ROOT,work,cubism)
    if old!=new:
        raise ValueError("The isolated ear drawables changed in the v4 yaw sweep")
    return {"before":before,"after":after,"render_sha256":new,"byte_identical":True}


def placement_rows():
    return [tracking.row(ParamAngleX=i) for i in audit.ANGLES]


def overlay(old,new,out):
    page=Image.new("RGB",(1470,1885),BG)
    draw=ImageDraw.Draw(page)
    LABEL(draw,20,8,"瀬尾凪　頬と顎の輪郭を5方向で比較",28)
    for x,name in ((50,"原画v2"),(410,"原画と試作v3"),(770,"原画と試作v4"),(1128,"試作v4")):
        LABEL(draw,x,47,name,19)
    report=[]
    for i,angle in enumerate(audit.ANGLES):
        art=audit.aligned_reference(audit.STEMS[i])
        before=Image.fromarray(old[i])
        after=Image.fromarray(new[i])
        art_contour=audit.CONTOURS[angle][0]
        art_ears=audit.EARS[angle][0]
        audit.CONTOURS[angle]=art_contour,ear.CONTOURS[angle]
        audit.EARS[angle]=art_ears,ear.EARS[angle]
        prev,prev_mask=audit.measurements(angle,art,before)
        overlay_v3=audit.overlay(art,before,angle,prev_mask)
        audit.CONTOURS[angle]=art_contour,CONTOURS[angle]
        after_data,after_mask=audit.measurements(angle,art,after)
        overlay_v4=audit.overlay(art,after,angle,after_mask)
        px=lambda im:im.crop(audit.RECT).resize((332,336),Image.Resampling.LANCZOS)
        y=78+i*354
        LABEL(draw,1,y+10,f"{angle:+d}°",16)
        for x,im in ((50,px(art)),(410,overlay_v3),(770,overlay_v4),(1128,px(after))):
            page.paste(im,(x,y))
        for measure,key in ((prev,"v3"),(after_data,"v4")):
            for feature in measure["contour"].values():
                feature[f"{key}_xy"]=feature.pop("v2_xy")
            measure["ears"][key]=measure["ears"].pop("v2")
        report.append({"angle":angle,"v3":prev,"v4":after_data})
    for x,col,text in ((53,audit.REFERENCE,"原画v2の輪郭点"),(322,audit.MODEL,"各試作の輪郭点")):
        draw.ellipse((x,1857,x+12,1869),fill=col)
        LABEL(draw,x+18,1850,text,16)
    page.save(out/"five-angle-v3-v4-overlay.png",optimize=True)
    tracking.dump(out/"five-angle-measurements.json",report)


def movie(old,new,rows,labels,audio,work,out):
    wav=work/"comparison.wav"
    with wave.open(str(wav),"wb") as f:
        f.setparams((1,2,tracking.RATE,0,"NONE","not compressed"))
        f.writeframes(audio.astype("<i2").tobytes())
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1260x720","-framerate",str(tracking.FPS),"-i","-","-i",str(wav),
             "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",
             str(out/"tracking-v3-v4-ritsu.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for i,(caption,style,time,_) in enumerate(labels):
            page=Image.new("RGB",(1260,720),BG)
            draw=ImageDraw.Draw(page)
            angle=rows[i]["ParamAngleX"]
            LABEL(draw,16,7,f"瀬尾凪　{caption}　{style}　{time:.2f}秒　顔X {angle:+.1f}°",24)
            for x,frame,version in ((18,old[i],"v3"),(641,new[i],"v4")):
                LABEL(draw,x,45,version,22)
                page.paste(v3.photo(frame,(77,0,563,960),(217,428)),(x+4,108))
                page.paste(v3.photo(frame,v3.ROI,(374,466)),(x+225,88))
            LABEL(draw,18,690,"瀬尾凪 / こまいろ日和 / CC BY 4.0　　VOICEVOX: 波音リツ",15)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode comparison")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--voice",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=tracking.package(work)
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    rows=placement_rows()
    before=tracking.render(V3/"runtime",rows,work,work,args.cubism,"v3-angle-matrix")
    after=tracking.render(runtime,rows,work,work,args.cubism,"v4-angle-matrix")
    for idx,angle in enumerate(audit.ANGLES):
        if abs(angle)<=8 and np.max(np.abs(before[idx].astype(np.int16)-after[idx]))>2:
            raise ValueError(f"Unexpected changes outside the turn endpoints at {angle}")
    overlay(before,after,out)
    ear_report=compare_ears(work,args.cubism)
    tracking.dump(out/"ear-reveal-check.json",ear_report)
    if args.quick:
        return
    manifest=tracking.read(work/"manifest.json")
    sweeps=v3.head_sweep(work,runtime,args.cubism)
    controls=tracking.checks(work,runtime,args.cubism,manifest)
    tracking.dump(out/"core-verification.json",
                  {"isolated_controls":len(controls),"samples":controls,"sweeps":sweeps,
                   "ear_drawables_byte_identical":ear_report["byte_identical"]})
    if args.voice:
        rows,audio,labels=v3.voice_timeline(manifest,args.voice)
        before=tracking.render(V3/"runtime",rows,work,work,args.cubism,"v3-voice")
        after=tracking.render(runtime,rows,work,work,args.cubism,"v4-voice")
        movie(before,after,rows,labels,audio,work,out)


if __name__=="__main__":
    main()
