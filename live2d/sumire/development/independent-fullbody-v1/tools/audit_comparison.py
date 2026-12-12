"""Audit the two Cubism Core render directories and mux their shared narration."""
import argparse
import csv
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parents[1]
FPS=24
WINDOWS=[
    ("GreetingWave",3.33,6.8,5.17),
    ("PresentPalm",7.28,11.07,9.17),
    ("PoliteBow",14.13,16.99,15.56),
    ("WeightShift",17.12,21.38,18.56),
    ("AngleReturn",21.55,26.00,22.68),
]
LABELS=[
    (0,3.32,"名乗り"),
    (3.32,7.28,"あいさつ  /  右手を振る"),
    (7.28,11.06,"説明  /  手のひら返し"),
    (11.06,17.12,"お礼  /  腰からの前傾"),
    (17.12,21.55,"左右の重心移動  /  両靴の接地"),
    (21.55,26.30,"顔の左右往復と正面復帰"),
]
BG=np.array([248,246,250],dtype=np.uint8)

def load(build,model,i):
    return np.asarray(Image.open(build/model/(f"frame-{i:04d}.png")).convert("RGB"))

def verify(build):
    for kind in ("old","new"):
        assert len(list((build/kind).glob("frame-*.png")))==631,kind
    out=HERE/"verification"
    start=load(build,"new",0)
    shoes=start[855:940,210:432]
    measurements=[]
    stills=[]
    special={0:"Front",122:"Wave",219:"Palm",374:"Bow",444:"Shift L",487:"Shift R",
             541:"Turn L",582:"Turn R",630:"Return"}
    prev=start
    sku=[]
    for i in range(631):
        t=i/FPS
        image=load(build,"new",i)
        mask=(abs(image.astype(np.int16)-BG).max(axis=2)>25)
        yy,xx=np.where(mask)
        assert len(yy)>40000,(i,len(yy))
        fp=int(np.any(shoes!=image[855:940,210:432],axis=2).sum())
        change=int(np.any(np.abs(image.astype(np.int16)-prev.astype(np.int16))>20,axis=2).sum())
        measurements.append((i,round(t,4),int(yy.min()),int(yy.max()),fp,change))
        sku.append(fp)
        if i in special:
            old=load(build,"old",i)
            stills.append((special[i],old,image))
        prev=image
    assert all(count==0 for count in sku),max(sku)
    assert np.array_equal(prev,start),"Final neutral or mouth differs from start"
    checks=[]
    for name,s,e,peak in WINDOWS:
        a,b,k=(round(v*FPS) for v in (s,e,peak))
        basis=load(build,"new",max(0,a-1))
        steady=load(build,"new",min(630,b+2))
        mid=load(build,"new",k)
        roi=(slice(18,225),slice(100,540)) if name=="AngleReturn" else (slice(235,840),slice(0,640))
        different=int(np.any(mid[roi]!=basis[roi],axis=2).sum())
        torso_return=bool(np.array_equal(steady[235:840],start[235:840]))
        assert torso_return and different>1500, (name,different,torso_return)
        checks.append(dict(action=name,
            timeline_seconds=[s,e],peak_seconds=peak,peak_changed_pixels=different,
            body_neutral_after=torso_return))
    with (out/"core-frames.tsv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,delimiter="\t",lineterminator="\n")
        writer.writerow(("frame","seconds","top","bottom","changed_shoe_roi_pixels","change_from_previous"))
        writer.writerows(measurements)
    data=dict(frames=631,fps=FPS,shoe_roi=[210,855,432,940],shoe_difference_frames=sum(bool(x) for x in sku),
              exact_final_neutral=True,head_peak_bow_y=measurements[374][2],head_neutral_y=measurements[0][2],
              test_stages=checks)
    (out/"core-results.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(data,indent=2))
    contact=Image.new("RGB",(1176,3*321),"#ece5ef")
    pen=ImageDraw.Draw(contact)
    for i,(name,old,new) in enumerate(stills):
        x=(i%3)*392
        y=(i//3)*321
        pen.text((x+8,y+7),name+"   |   v14 / new",fill="#392c40")
        for j,a in enumerate((old,new)):
            frame=Image.fromarray(a)
            frame=frame.resize((193,297),Image.Resampling.LANCZOS)
            contact.paste(frame,(x+2+j*195,y+21))
    contact.save(out/"core-comparison-stills.jpg",quality=92,subsampling=0)

def encode(build):
    def text_draw(name,s,size,color,y,x,at=""):
        (build/(name+".txt")).write_text(s,encoding="utf-8")
        return (f"drawtext=fontfile='C\\:/Windows/Fonts/YuGothB.ttc':"
                f"textfile={name}.txt:fontsize={size}:fontcolor={color}:y={y}:x={x}{at}")
    filter=("[0:v]scale=446:686:flags=lanczos[previous];"
            "[1:v]scale=446:686:flags=lanczos[new];"
            "[previous][new]hstack,pad=920:788:14:53:color=0xF8F6FA,"
            "drawbox=x=459:y=53:w=2:h=676:color=0xCEBFD7:t=fill,")
    draws=[
        text_draw("left-title","公開済み v14",25,"0x392641",14,"230-tw/2"),
        text_draw("right-title","新規全身モデル v1",25,"0x392641",14,"690-tw/2"),
        text_draw("credit","VOICEVOX:雨晴はう（ノーマル）  /  © こまいろ日和",16,"0x66516C",765,"(w-tw)/2"),
    ]
    for i,(a,b,s) in enumerate(LABELS):
        condition=f":enable='gte(t,{a})*lt(t,{b})'"
        draws.append(text_draw("scene"+str(i),s,23,"0x392641",732,"(w-tw)/2",condition))
    output=HERE/"preview/sumire-v14-independent-v1-voiced-comparison.mp4"
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-framerate","24","-i","old/frame-%04d.png",
                    "-framerate","24","-i","new/frame-%04d.png","-i","comparison.wav",
                    "-filter_complex_threads","2","-filter_complex",filter+",".join(draws)+"[v]",
                    "-map","[v]","-map","2:a:0","-af","loudnorm=I=-17:TP=-1.5:LRA=8,apad",
                    "-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",
                    "-c:a","aac","-b:a","160k","-ar","48000","-shortest","-movflags","+faststart",str(output)],
                    cwd=build,check=True)
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(output),"-f","null","-"],check=True)

if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("build",type=Path)
    base=args.parse_args().build.resolve()
    verify(base)
    encode(base)
