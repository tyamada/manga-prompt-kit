"""Render identical Core inputs for the original tracking rig and the art-based revision."""
import argparse
import json
from pathlib import Path
import math
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v1")
sys.path.insert(0,str(OLD/"source"))
import preview_tracking as tracking

# Keep the shared renderer and the v1 pose/control recipe. Extra expression
# channels are ignored by Core when the v1 model is loaded.
tracking.ROOT = ROOT
OLD_PARAMETERS=tuple(tracking.BASE)
tracking.BASE.update(ParamNagiSurprise=0,ParamNagiThoughtLip=0)

def old_rows(rows):
    return [{key:values[key] for key in OLD_PARAMETERS} for values in rows]

EXPRESSIONS = tracking.EXPRESSIONS
EXPRESSIONS["Think"][1]["ParamNagiThoughtLip"] = 1
EXPRESSIONS["Surprised"][1]["ParamNagiSurprise"] = 1
BG=tracking.BG
LABEL=tracking.display_label
ROI=(229,44,412,272)
ANGLES=(-16,-12,-8,-4,0,4,8,12,16)


def photo(frame,box=ROI,shape=(263,328)):
    return Image.fromarray(frame).crop(box).resize(shape,Image.Resampling.LANCZOS)


def cases():
    rows=[]
    names=[]
    for angle in ANGLES:
        variant = {**tracking.expression("Relieved",.75),"ParamEyeLOpen":.55,
                   "ParamEyeROpen":1,"ParamEyeBallX":-.40,"ParamEyeBallY":-.29,
                   "ParamMouthOpenY":.46,"ParamMouthForm":.20}
        rows.append(tracking.row(ParamAngleX=angle,**variant))
        names.append(f"顔X {angle:+d}°")
    test=(
        ("通常顔と発話",-12,"Think",0,1,1,.60),
        ("少し考える・片目", -8, "Think", .55, 0, 1, .48),
        ("少し考える・半目", -4, "Think", 1, .53, .53, .22),
        ("静かに驚く・半目", 0, "Surprised", .55, .55, .60, .49),
        ("静かに驚く・閉眼", 4, "Surprised", 1, 0, 0, .70),
        ("安心して笑う・片目", 8, "Relieved", .55, 1, 0, .43),
        ("安心して笑う・発話", 12, "Relieved", 1, .82, .77, .67),
    )
    for name, angle, style, blend, left, right, mouth in test:
        controls=tracking.expression(style,blend)
        controls.update(ParamEyeLOpen=left,ParamEyeROpen=right,
                        ParamEyeBallX=.41,ParamEyeBallY=.37,ParamMouthOpenY=mouth,
                        ParamMouthForm=-.42)
        rows.append(tracking.row(ParamAngleX=angle,**controls))
        names.append(name)
    return rows,names


def stills(old,new,names,path):
    width,height=198,511
    for offset,limit,title,file in ((0,9,"顔向きの途中　入力と画角を統一","turns-before-after.png"),
                                    (9,len(names),"表情・まばたき・視線・発話","expressions-before-after.png")):
        page=Image.new("RGB",(width*(limit-offset)+45,height),BG)
        draw=ImageDraw.Draw(page)
        LABEL(draw,12,5,title,22)
        LABEL(draw,8,130,"v1",17)
        LABEL(draw,8,355,"v2",17)
        for column,i in enumerate(range(offset,limit)):
            x=40+column*width
            LABEL(draw,x+4,37,names[i],14)
            page.paste(photo(old[i],shape=(182,221)),(x+3,57))
            page.paste(photo(new[i],shape=(182,221)),(x+3,281))
        page.save(path/file,optimize=True)


def head_sweep(work,runtime,cubism):
    angles=np.linspace(-16,16,129)
    report=[]
    for key,left,right in (("open",1,1),("wink",0,.56),("closed",0,0)):
        rows=[tracking.row(ParamAngleX=float(angle),ParamEyeLOpen=left,ParamEyeROpen=right,
                           ParamEyeBallX=.58,ParamEyeBallY=-.35,ParamNagiSurprise=.30,
                           ParamMouthOpenY=.55,ParamMouthSmile=.62) for angle in angles]
        frames=tracking.render(runtime,rows,work,work,cubism,"sweep-"+key)
        x1,y1,x2,y2=ROI
        region=frames[:,y1:y2,x1:x2].astype(np.int16)
        delta=np.abs(np.diff(region,axis=0))
        change=(np.max(delta,axis=3)>15).sum(axis=(1,2))
        median=float(np.median(change))
        peak=int(np.max(change))
        if peak>max(3000,6*median) or not peak:
            raise ValueError(f"{key}: unexpected head-turn jump {peak}")
        if np.any(frames[:,360:,:,:] != frames[0,360:,:,:]):
            raise ValueError(f"{key}: face yaw changed lower body")
        report.append({"eyes":key,"samples":len(rows),"angle_step":.25,
                       "median_changed_pixels":median,"max_changed_pixels":peak,
                       "max_step_angle":float(angles[int(np.argmax(change))+1])})
    return report


def voice_timeline(manifest,voice):
    rows,audio,labels=tracking.signals(manifest,voice)
    for values,(_,_,t,_) in zip(rows,labels):
        # Sweep through the authored keys and pass the in-betweens during speech.
        values["ParamAngleX"]=float(16*math.sin(2*math.pi*t/2.55))
    return rows,audio,labels


def video(old,new,rows,labels,audio,work,out):
    wav=work/"comparison.wav"
    with wave.open(str(wav),"wb") as f:
        f.setparams((1,2,tracking.RATE,0,"NONE","not compressed"))
        f.writeframes(audio.astype("<i2").tobytes())
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1260x720","-framerate",str(tracking.FPS),"-i","-","-i",str(wav),
             "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",
             str(out/"tracking-v1-v2-ritsu.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for i,(caption,style,time,_) in enumerate(labels):
            page=Image.new("RGB",(1260,720),BG)
            draw=ImageDraw.Draw(page)
            angle=rows[i]["ParamAngleX"]
            LABEL(draw,16,7,f"瀬尾凪　{caption}　{style}　{time:.2f}秒　顔X {angle:+.1f}°",24)
            for x,frame,version in ((18,old[i],"v1"),(641,new[i],"v2")):
                LABEL(draw,x,45,version,22)
                page.paste(photo(frame,(77,0,563,960),(217,428)),(x+4,108))
                page.paste(photo(frame,ROI,(374,466)),(x+225,88))
            LABEL(draw,18,690,"瀬尾凪 / こまいろ日和 / CC BY 4.0　　VOICEVOX: 波音リツ",15)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode comparison")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("work","cubism"):
        parser.add_argument(arg,type=Path)
    parser.add_argument("--voice",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=tracking.package(work)
    manifest=tracking.read(work/"manifest.json")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    rows,names=cases()
    old=tracking.render(OLD/"runtime",old_rows(rows),work,work,args.cubism,"matrix-before")
    new=tracking.render(runtime,rows,work,work,args.cubism,"matrix-after")
    stills(old,new,names,out)
    if args.quick:
        return
    sweeps=head_sweep(work,runtime,args.cubism)
    tests=tracking.checks(work,runtime,args.cubism,manifest)
    tracking.dump(out/"core-verification.json",
                  {"isolated_controls":len(tests),"samples":tests,"sweeps":sweeps,
                   "motion_cels":manifest["cel_count"],
                   "reference_landmarks":tracking.read(work/"source-measurements.json")})
    if args.voice:
        rows,audio,labels=voice_timeline(manifest,args.voice)
        old=tracking.render(OLD/"runtime",old_rows(rows),work,work,args.cubism,"voice-before")
        new=tracking.render(runtime,rows,work,work,args.cubism,"voice-after")
        video(old,new,rows,labels,audio,work,out)


if __name__=="__main__":
    main()
