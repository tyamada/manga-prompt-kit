"""Recheck the revised weight shift against its v3 source drawings."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
MODEL=ROOT.with_name("nagi-fullbody-new-art-v3-shift-rig-v1")
AUDIT=ROOT.with_name("nagi-fullbody-new-art-v3-shift-comparison")
sys.path.insert(0,str(AUDIT))
from audit_shift import BG, FILES, NAMES, art_frame, display_label, render, sample, stats

FPS=60
KEYS=((0,0),(8,0),(30,1),(56,2),(76,2),(106,3),(136,4),(154,4),(186,0),(204,0))
CASE_FRAMES=(90,96,106,122,124,126)
HIP_CROP=(174,365,464,573)
SHOE_CROP=(251,862,388,930)


def refs(i):
    current=bisect_right([f for f,_ in KEYS],i)-1
    if i==KEYS[current][0]:
        return (KEYS[current][1],)*2
    return KEYS[current][1],KEYS[current+1][1]


def panel_images(i,frames,art):
    before,after=refs(i)
    return ((f"前の基準原画　{NAMES[before]}",art[before]),
            ("修正版 v1　Cubism Core",Image.fromarray(frames[i])),
            (f"次の基準原画　{NAMES[after]}",art[after]))


def video(out,frames,art):
    ffmpeg=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
            "-pix_fmt","rgb24","-video_size","1440x800","-framerate",str(FPS),"-i","-",
            "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
            str(out/"shift-v1-art-full-comparison.mp4")]
    with subprocess.Popen(ffmpeg,stdin=subprocess.PIPE) as encoder:
        for i in range(len(frames)):
            canvas=Image.new("RGB",(1440,800),BG)
            draw=ImageDraw.Draw(canvas)
            display_label(draw,16,4,f"瀬尾凪「左右の重心移動」 修正版v1と原画v3　{i/FPS:.3f}秒",22)
            for j,(title,im) in enumerate(panel_images(i,frames,art)):
                x=j*480
                display_label(draw,x+18,37,title,18)
                main=im.crop((105,0,535,960)).resize((310,692),Image.Resampling.LANCZOS)
                canvas.paste(main,(x+85,62))
            for x in (479,959):
                draw.line((x,36,x,753),fill=(184,190,204),width=2)
            display_label(draw,16,774,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            encoder.stdin.write(canvas.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg export failed")


def center_sheet(out,frames,art):
    canvas=Image.new("RGB",(1110,1070),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,16,7,"中央通過　左＝前の原画　中央＝修正版v1　右＝次の原画",22)
    labels=("中央へ戻る途中の袖口・指先とひだ","中央へ戻る途中の足の接地","中央のキー姿勢と足の接地")
    for row,(i,title) in enumerate(zip(CASE_FRAMES[:3],labels)):
        y=40+row*340
        display_label(draw,16,y,f"{i/FPS:.3f}秒　{title}",18)
        for col,(header,img) in enumerate(panel_images(i,frames,art)):
            x=col*367+27
            display_label(draw,x,y+27,header,15)
            canvas.paste(img.crop(HIP_CROP),(x,y+49))
            canvas.paste(img.crop(SHOE_CROP),(x+76,y+259))
            draw.line((x+74,y+317,x+220,y+317),fill=(190,86,43),width=1)
            if col==1 and i==90:
                draw.rectangle((x+19,y+144,x+72,y+249),outline=(198,75,30),width=2)
                draw.rectangle((x+226,y+144,x+280,y+249),outline=(198,75,30),width=2)
    canvas.save(out/"shift-v1-center-contact.png")


def hem_sheet(out,frames,art):
    canvas=Image.new("RGB",(1100,680),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,15,6,"画面右へ移る途中の裾　左＝重心移動03　中央＝修正版v1　右＝重心移動04",20)
    focus=(231,479,394,563)
    for j,i in enumerate(CASE_FRAMES[3:]):
        y=40+210*j
        display_label(draw,16,y,f"{i/FPS:.3f}秒　裾の中央より少し左",18)
        for col,(title,im) in enumerate(panel_images(i,frames,art)):
            x=col*365+16
            display_label(draw,x,y+26,title,15)
            tile=im.crop(focus).resize((326,168),Image.Resampling.NEAREST)
            canvas.paste(tile,(x,y+48))
            if col==1:
                left,top=focus[:2]
                draw.rectangle((x+2*(309-left),y+48+2*(530-top),x+2*(327-left),y+48+2*(547-top)),
                               outline=(196,75,30),width=2)
    canvas.save(out/"shift-v1-central-hem-detail.png")


def hem_skin(frame):
    # A narrow region covers the local center-left hem notch without
    # counting the naturally lower exposed thigh at the side of the skirt.
    area=frame[528:545,308:331].astype(np.int16)
    red,_,blue=area.transpose(2,0,1)
    y,x=np.where((red>150)&(red-blue>25))
    return {"x":int(x[0]+308),"y":int(y[0]+528)} if len(y) else None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("work","cubism","javac"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    runtime=MODEL/"runtime"
    motion=json.loads((runtime/"shift.motion3.json").read_text(encoding="utf-8"))
    subprocess.run([str(args.javac),"--release","17","-cp",str(args.cubism/"lib/Live2DCubismCore.jar"),
                    "-d",str(work),str(AUDIT.with_name("nagi-fullbody-new-art-v1")/"source/RenderComparison.java")],
                   check=True)
    times=[i/FPS for i in range(round(motion["Meta"]["Duration"]*FPS)+1)]
    frames=render(runtime,[{"ParamNagiShiftFrame":sample(motion["Curves"][0],t)} for t in times],
                  work,work,args.cubism,"shift-v1-recheck")
    artwork=[art_frame(name) for name in FILES]
    measures=[stats(frame) for frame in frames]
    shoes=np.asarray([m["shoes_xy"] for m in measures])
    center=shoes[76:137]
    result={"frames":len(frames),"fps":FPS,"shoe_min_xy":shoes.min(axis=0).tolist(),
            "shoe_max_xy":shoes.max(axis=0).tolist(),"center_interval_seconds":[76/FPS,136/FPS],
            "center_shoe_min_xy":center.min(axis=0).tolist(),"center_shoe_max_xy":center.max(axis=0).tolist(),
            "idle_matches_from_3_10":all(np.array_equal(frames[0],f) for f in frames[186:]),
            "hem_skin_samples":[{"time":i/FPS,"local_skin_top":hem_skin(frames[i])}
                                for i in range(118,137,2)],
            "reference_local_skin_top":{"shift_03":hem_skin(np.asarray(artwork[3])),
                                        "shift_04":hem_skin(np.asarray(artwork[4]))},
            "cases":[{"time":i/FPS,"reference_drawings":[FILES[j] for j in refs(i)],
                      **measures[i]} for i in CASE_FRAMES]}
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    (out/"shift-v1-art-recheck.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    center_sheet(out,frames,artwork)
    hem_sheet(out,frames,artwork)
    video(out,frames,artwork)


if __name__=="__main__":
    main()
