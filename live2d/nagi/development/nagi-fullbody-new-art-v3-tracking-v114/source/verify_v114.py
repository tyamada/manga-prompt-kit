"""Render the same performance in v113/v114, with the original voice at t=0."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from package_v114 import DEV,FPS,STAGES,POSES,END,schedule,AUDIO_CREDIT,write

import sys
sys.path.insert(0,str(DEV/"nagi-fullbody-phase-2-5/source"))
from compare_baseline import previous

SIZE=(1440,810)
CAPTIONS={"wave":"あいさつ","explain":"説明","bow":"お礼","shift":"左右の重心移動","TurnCheck":"顔の左右往復"}
FULL=(68,27,572,935)
DETAILS={"wave":(87,164,322,465),"explain":(93,159,329,462),
         "bow":(180,66,463,457),"shift":(145,280,488,553),"TurnCheck":(214,42,432,263),
         "idle":(224,68,418,252)}
BG="#f4f6f8"
INK="#162438"


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc",size)


def crop(im,box,width,height):
    tile=im.crop(box)
    scale=min(width/tile.width,height/tile.height)
    return tile.resize((round(tile.width*scale),round(tile.height*scale)),Image.Resampling.LANCZOS)


def stage(frame):
    name,start=next(((k,i) for k,i in reversed(STAGES) if frame>=i),("idle",0))
    return ("idle",494) if frame>=494 else (name,start)


def board(before,after,f):
    im=Image.new("RGB",SIZE,BG)
    draw=ImageDraw.Draw(im)
    name,start=stage(f)
    title=CAPTIONS.get(name,"表情・まばたき・口")
    draw.text((23,13),f"瀬尾凪　{title}　{f/FPS:.2f} 秒",font=font(30),fill=INK)
    draw.text((25,60),"同一画角　左 v113 ／ 右 v114　音声・口形とも開始0秒",font=font(18),fill=INK)
    for i,(frame,version) in enumerate(((before,"v113 修正前"),(after,"v114 修正後"))):
        x=19+i*711
        draw.text((x+11,98),version,font=font(24),fill=INK)
        model=Image.fromarray(frame)
        full=crop(model,FULL,378,634)
        close=crop(model,DETAILS[name],318,407)
        im.paste(full,(x+(379-full.width)//2,132))
        im.paste(close,(x+379+(318-close.width)//2,222))
    draw.line((719,103,719,770),fill="#bcc7d1")
    draw.text((23,781),f"瀬尾凪 / こまいろ日和 / CC BY 4.0（映像）　{AUDIO_CREDIT}",font=font(16),fill=INK)
    return im


def make_video(path,voice,before,after):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{SIZE[0]}x{SIZE[1]}","-r",str(FPS),"-i","-","-i",str(voice),
        "-map","0:v","-map","1:a","-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","160k","-movflags","+faststart",str(path)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for f,(a,b) in enumerate(zip(before,after,strict=True)):
            process.stdin.write(board(a,b,f).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Could not encode the comparison.")


def compare_audio(path,voice):
    with wave.open(str(voice)) as stream:
        rate=stream.getframerate()
        source=np.frombuffer(stream.readframes(stream.getnframes()),"<i2").astype(np.float64)
    playback=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:a",
         "-ac","1","-ar",str(rate),"-f","s16le","-"]),"<i2").astype(np.float64)
    comparisons=[]
    for begin in (1,5,10):
        start=rate*begin
        reference=source[start:start+rate]
        window=playback[start-250:start+rate+250]
        score=np.correlate(window,reference,mode="valid")
        compared=window[int(score.argmax()):int(score.argmax())+len(reference)]
        comparisons.append({"start_s":begin,"lag_samples":int(score.argmax())-250,
                            "correlation":round(float(np.corrcoef(reference,compared)[0,1]),6)})
    return {"wav_sha256":hashlib.sha256(voice.read_bytes()).hexdigest(),"sample_rate":rate,
            "audio_start_s":0,"visual_time_origin_s":0,"tempo_or_sync_edit":False,"check":comparisons}


def main(before,after,voice,scratch,classes,cubism,output):
    scratch.mkdir(parents=True,exist_ok=True)
    output.mkdir(parents=True,exist_ok=True)
    cv2.setNumThreads(2)
    inputs=[schedule(model) for model in (before,after)]
    frames=[previous.preview_runtime.render(model,rows,scratch,classes,cubism,name)
            for model,rows,name in zip((before,after),inputs,("continuity-v113","continuity-v114"),strict=True)]
    result={"fps":FPS,"frames":len(frames[0]),"motion_keys":{},"parts":{}}
    for (name,start) in STAGES:
        stop=next((i for _,i in STAGES if i>start),494)
        result["motion_keys"][name]={"key_comparison_frames":[start+i for i in POSES[name]],
            "start_s":round(start/FPS,3),"preview_until_s":round(stop/FPS,3)}
        l,t,r,b=DETAILS[name]
        region=[data[start:stop:2,t:b:2,l:r:2].astype(np.int16) for data in frames]
        scores=[np.abs(np.diff(data,axis=0)).mean(axis=(1,2,3)) for data in region]
        result["parts"][name]={"adjacent_rgb_delta_p95":[round(float(np.percentile(s,95)),3) for s in scores],
            "adjacent_rgb_delta_max":[round(float(s.max()),3) for s in scores]}
    result["feet_pixels_identical"]=bool(np.array_equal(frames[0][:,835:],frames[1][:,835:]))
    result["return_to_idle_identical"]={label:bool(np.array_equal(f[0],f[-1])) for label,f in zip(("v113","v114"),frames)}
    result["same_mouth_curves"]=all(rows["ParamMouthOpenY"]==other["ParamMouthOpenY"] and rows["ParamMouthForm"]==other["ParamMouthForm"]
                                  for rows,other in zip(*inputs,strict=True))
    path=output/"v113-v114-continuity-ritsu.mp4"
    make_video(path,voice,*frames)
    result["audio"]=compare_audio(path,voice)
    write(output/"continuity-verification.json",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("before","after","voice","scratch","classes","cubism","output"):
        parser.add_argument(field,type=Path)
    main(**vars(parser.parse_args()))
