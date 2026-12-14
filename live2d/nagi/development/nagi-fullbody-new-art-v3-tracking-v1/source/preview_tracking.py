"""Package the tracking runtime and verify compound facial input."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import wave

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OLDER=ROOT.with_name("nagi-fullbody-new-art-v1")
AUDIT=ROOT.with_name("nagi-fullbody-new-art-v3-bow-comparison")
sys.path[:0]=[str(AUDIT),str(OLDER/"source")]
from compare_bow import BG,display_label
from preview_runtime import render,read_voice

BASE={"ParamNagiTrackingFrame":0,"ParamAngleX":0,"ParamAngleY":0,"ParamAngleZ":0,
      "ParamEyeLOpen":1,"ParamEyeROpen":1,"ParamEyeBallX":0,"ParamEyeBallY":0,
      "ParamBrowLY":0,"ParamBrowRY":0,"ParamEyeLSmile":0,"ParamEyeRSmile":0,
      "ParamMouthOpenY":0,"ParamMouthForm":0,"ParamMouthSmile":0}
EXPRESSIONS={
    "Think":("少し考える",{"ParamBrowLY":-.28,"ParamBrowRY":.46,"ParamEyeBallY":.31,
                         "ParamMouthForm":-.16}),
    "Surprised":("静かに驚く",{"ParamBrowLY":.68,"ParamBrowRY":.63,"ParamMouthOpenY":.20,
                           "ParamMouthForm":-.24}),
    "Relieved":("安心して笑う",{"ParamBrowLY":.15,"ParamBrowRY":.13,"ParamEyeLSmile":.68,
                             "ParamEyeRSmile":.68,"ParamMouthSmile":.65}),
}
GROUPS={"wave":("あいさつ","wave"),"explain":("説明","present"),
        "bow":("お礼","thanks"),"shift":("左右の重心移動","face")}
FPS=30
RATE=24000
ZOOM=(234,91,407,296)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path,value):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def package(work):
    runtime=ROOT/"runtime"
    runtime.mkdir(exist_ok=True)
    textures=sorted(work.glob("texture_*.png"),key=lambda p:int(p.stem.rsplit("_",1)[1]))
    for file in [work/(ROOT.name+".moc3"),*textures]:
        shutil.copyfile(file,runtime/file.name)
    expressions=[]
    for name,(caption,values) in EXPRESSIONS.items():
        file="expressions/"+name+".exp3.json"
        dump(runtime/file,{"Type":"Live2D Expression","FadeInTime":.25,"FadeOutTime":.25,
                           "Parameters":[{"Id":key,"Value":value,"Blend":"Add"} for key,value in values.items()]})
        expressions.append({"Name":caption,"File":file})
    motions={}
    for key,(caption,_) in GROUPS.items():
        file="motions/"+key+".motion3.json"
        dump(runtime/file,read(work/(key+".motion3.json")))
        motions[caption]=[{"File":file,"FadeInTime":0,"FadeOutTime":0}]
    refs={"Moc":ROOT.name+".moc3","Textures":[p.name for p in textures],
          "Expressions":expressions,"Motions":motions}
    dump(runtime/(ROOT.name+".model3.json"),{"Version":3,"FileReferences":refs,
         "Groups":[{"Target":"Parameter","Name":"EyeBlink","Ids":["ParamEyeLOpen","ParamEyeROpen"]},
                   {"Target":"Parameter","Name":"LipSync","Ids":["ParamMouthOpenY"]}],"HitAreas":[]})
    return runtime


def row(**overrides):
    return {**BASE,**overrides}


def expression(key,strength):
    return {name:value*strength for name,value in EXPRESSIONS[key][1].items()}


def matrix_rows(manifest):
    result=[]
    for x in (-16,-8,0,8,16):
        result.append((f"顔の向き {x:+d}°",row(ParamAngleX=x)))
    for name in EXPRESSIONS:
        title=EXPRESSIONS[name][0]
        for v in (.5,1):
            result.append((f"{title} {int(100*v)}%",row(**expression(name,v))))
    result.extend((
        ("片目・視線・発話",row(ParamAngleX=-12,ParamEyeLOpen=0,ParamEyeBallX=.70,
                            ParamMouthOpenY=.46,ParamMouthForm=.3,ParamMouthSmile=.6)),
        ("半目・視線・発話",row(ParamAngleX=0,ParamEyeLOpen=.5,ParamEyeROpen=.5,ParamEyeBallY=-.7,
                            ParamMouthOpenY=.32,ParamMouthForm=-.4)),
        ("閉眼・発話",row(ParamAngleX=12,ParamEyeLOpen=0,ParamEyeROpen=0,ParamMouthOpenY=.70)),
    ))
    for key,at in (("bow",42),("shift",66)):
        cel=manifest["clips"][key][at]
        title=GROUPS[key][0]
        for open_value in (0,.42,.77):
            result.append((f"{title} 口 {open_value:.2f}",
                           row(ParamNagiTrackingFrame=cel,ParamAngleX=9,ParamEyeLOpen=.5,
                               ParamEyeBallX=-.42,ParamMouthOpenY=open_value,ParamMouthSmile=.52)))
    for v in (0,.18,.42,.70,1):
        result.append((f"微笑みと開口 {v:.2f}",row(ParamMouthOpenY=v,ParamMouthForm=.26,ParamMouthSmile=.60)))
    return result


def contact(out,rendered,labels):
    sheet=Image.new("RGB",(1500,math.ceil(len(rendered)/6)*292+42),BG)
    draw=ImageDraw.Draw(sheet)
    display_label(draw,14,7,"瀬尾凪　顔向き・表情の中間形状・まばたき・発話",23)
    for i,(frame,label) in enumerate(zip(rendered,labels)):
        x,y=i%6*250,42+i//6*292
        display_label(draw,x+8,y+2,label,16)
        roi=Image.fromarray(frame).crop(ZOOM)
        sheet.paste(roi.resize((221,262),Image.Resampling.LANCZOS),(x+14,y+25))
    sheet.save(out/"tracking-face-matrix.png")


def signals(manifest,voice):
    rows=[]
    audio=[]
    labels=[]
    peaks={"a":.91,"i":.53,"u":.44,"e":.73,"o":.79,"N":.12}
    forms={"a":.19,"i":.45,"u":-.44,"e":.37,"o":-.46}
    for index,(key,(caption,role)) in enumerate(GROUPS.items()):
        track=manifest["clips"][key]
        signal,schedule=read_voice(voice,role)
        start=.19
        if key=="bow":
            start=.47
        if key=="shift":
            start=.31
        audio_size=max(len(track),math.ceil((start+len(signal)/RATE)*FPS)+3)
        segment=np.zeros(audio_size*(RATE//FPS),dtype=np.int16)
        at=round(start*RATE)
        segment[at:at+len(signal)]=signal
        audio.append(segment)
        mouth=0
        for i in range(audio_size):
            t=i/FPS
            val=0
            width=0
            for begin,end,vowel in schedule:
                if begin<=t-start<end:
                    u=(t-start-begin)/max(end-begin,.02)
                    val=peaks.get(vowel.lower(),0)*min(1,3.5*u,3.5*(1-u))
                    width=forms.get(vowel.lower(),0)
                    break
            mouth=mouth*.40+val*.60
            blink=lambda phase:1-.99*math.exp(-((t-phase)/.070)**2)
            style=list(EXPRESSIONS)[index%3]
            controls=expression(style,.52+.36*math.sin(t*1.3)**2)
            controls.update(ParamNagiTrackingFrame=track[min(i,len(track)-1)],
                            ParamAngleX=15*math.sin(t*1.65-.35),
                            ParamAngleY=7*math.sin(t*2.0+.6),
                            ParamAngleZ=4*math.sin(t*1.16),
                            ParamEyeLOpen=blink(.86),ParamEyeROpen=blink(.92),
                            ParamEyeBallX=.56*math.sin(t*2.4),
                            ParamEyeBallY=.39*math.sin(t*2.1+.9),
                            ParamMouthOpenY=mouth,ParamMouthForm=width)
            rows.append(row(**controls))
            labels.append((caption,EXPRESSIONS[style][0],t,controls["ParamAngleX"]))
    return rows,np.concatenate(audio),labels


def movie(out,work,frames,audio,labels):
    wav=work/"voice-preview.wav"
    with wave.open(str(wav),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE","not compressed"))
        f.writeframes(audio.astype("<i2").tobytes())
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
         "-pix_fmt","rgb24","-video_size","1080x760","-framerate",str(FPS),"-i","-",
         "-i",str(wav),"-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac",
         "-movflags","+faststart",str(out/"tracking-ritsu-preview.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for frame,(caption,style,pose,angle) in zip(frames,labels):
            screen=Image.new("RGB",(1080,760),BG)
            paint=ImageDraw.Draw(screen)
            display_label(paint,17,7,f"瀬尾凪　{caption}　｜　{style}　{pose:.2f}秒　顔X {angle:+.1f}°",22)
            src=Image.fromarray(frame)
            screen.paste(src.crop((74,0,566,960)).resize((350,680),Image.Resampling.LANCZOS),(20,54))
            screen.paste(src.crop(ZOOM).resize((502,596),Image.Resampling.LANCZOS),(472,80))
            display_label(paint,18,735,"瀬尾凪 / こまいろ日和 / CC BY 4.0　　VOICEVOX: 波音リツ",14)
            encoder.stdin.write(screen.tobytes())
        encoder.stdin.close()
        if encoder.wait():raise RuntimeError("Could not encode the preview")


def checks(work,runtime,cubism,manifest):
    paired=[]
    for angle in (-16,-8,0,8,16):
        for key in ("idle","bow","shift"):
            cel=0 if key=="idle" else manifest["clips"][key][42 if key=="bow" else 66]
            reference=row(ParamNagiTrackingFrame=cel,ParamAngleX=angle)
            interventions=(
                ("brow_l",{"ParamBrowLY":.55}),
                ("brow_r",{"ParamBrowRY":.55}),
                ("blink_both",{"ParamEyeLOpen":0,"ParamEyeROpen":0}),
                ("blink_left",{"ParamEyeLOpen":0}),
                ("blink_right",{"ParamEyeROpen":0}),
                ("gaze_x",{"ParamEyeBallX":.65}),
                ("gaze_y",{"ParamEyeBallY":.48}),
                ("mouth_open",{"ParamMouthOpenY":.67}),
                ("mouth_width_open",{"ParamMouthOpenY":.67,"ParamMouthForm":.75}),
                ("mouth_smile_open",{"ParamMouthOpenY":.67,"ParamMouthSmile":.65}),
                ("combined",{
                    **expression("Relieved",.65),"ParamEyeLOpen":.48,"ParamEyeROpen":0,
                    "ParamEyeBallX":.41,"ParamEyeBallY":-.31,"ParamMouthOpenY":.61,
                }),
            )
            paired.append((angle,key,reference,interventions))
    flattened=[]
    for _,_,base,items in paired:
        flattened.extend((base,*({**base,**params} for _,params in items)))
    frames=render(runtime,flattened,work,work,cubism,"tracking-checks")
    report=[]
    offset=0
    for angle,key,_,items in paired:
        baseline=frames[offset].astype(np.int16)
        offset+=1
        opened=None
        for label,_ in items:
            frame=frames[offset].astype(np.int16)
            reference=opened if label in ("mouth_width_open","mouth_smile_open") else baseline
            diff=np.max(abs(frame-reference),axis=2)>7
            if label=="mouth_open":
                opened=frame
            if not diff.any() or diff[360:].any():
                raise ValueError(f"{key} {angle} {label} failed to change the face only")
            y,x=np.where(diff)
            report.append({"angle_x":angle,"gesture":key,"control":label,
                           "changed_pixels":int(diff.sum()),"box":[int(x.min()),int(y.min()),int(x.max()),int(y.max())]})
            offset+=1
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("work","cubism"):
        parser.add_argument(k,type=Path)
    parser.add_argument("--voice",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=package(work)
    manifest=read(work/"manifest.json")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    matrix=matrix_rows(manifest)
    frames=render(runtime,[r for _,r in matrix],work,work,args.cubism,"tracking-matrix")
    contact(out,frames,[label for label,_ in matrix])
    if args.quick:
        return
    report=checks(work,runtime,args.cubism,manifest)
    dump(out/"core-verification.json",{"samples":report,"distinct_cases":len(report),
         "motion_cels":manifest["cel_count"],"clips":{k:len(v) for k,v in manifest["clips"].items()}})
    if args.voice is not None:
        rows,audio,labels=signals(manifest,args.voice)
        frames=render(runtime,rows,work,work,args.cubism,"tracking-voice")
        movie(out,work,frames,audio,labels)


if __name__=="__main__":
    main()
