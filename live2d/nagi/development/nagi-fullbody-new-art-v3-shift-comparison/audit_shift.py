"""Compare the full weight-shift runtime motion against the five v3 drawings."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT.with_name("nagi-fullbody-new-art-v3-bow-comparison")
MODEL = ROOT.with_name("nagi-fullbody-new-art-v1")
sys.path.insert(0,str(REFERENCE))
from compare_bow import BG, art_frame, display_label, render, sample

FPS = 60
KEYS = ((0,0),(.12,0),(.50,1),(.94,2),(1.26,2),(1.76,3),(2.26,4),(2.57,4),(3.11,0),(3.40,0))
PINS = (0,.50,.94,1.76,2.26,3.11,3.24,3.25,3.40)
FILES = ("idle","shift-01","shift-02","shift-03","shift-04")
NAMES = ("待機","重心移動01","重心移動02","重心移動03","重心移動04")
UPPER = (185,57,455,295)
MID = (180,353,460,596)
CASES = (
    (19,MID,"差し替え途中の袖口と手",((193,442,238,550),(394,442,456,550))),
    (42,UPPER,"画面左の髪・目元と襟の薄い重なり",((222,85,315,203),(272,191,363,251))),
    (44,MID,"袖口と指先の輪郭",((192,442,237,546),(389,439,436,551))),
    (89,MID,"左から中央へ戻るときのひだと指先",((240,363,390,549),(187,461,236,552),(391,461,444,554))),
    (119,MID,"右へ乗る途中のひだと袖口・指先",((249,365,411,550),(196,447,239,549),(403,455,452,556))),
    (169,UPPER,"待機へ戻る途中のあご・襟・髪",((252,116,364,222),(236,143,286,262))),
)


def references(time):
    i=bisect_right([t for t,_ in KEYS],time)-1
    return KEYS[i][1],KEYS[min(i+1,len(KEYS)-1)][1]


def stats(image):
    frame=np.asarray(image)
    region=frame[530:678,272:369].astype(np.int16)
    skin=(region[:,:,0]>140)&(region[:,:,0]-region[:,:,2]>24)
    hem=int(np.flatnonzero(skin.sum(axis=1)>=40)[0])+530
    skirt=frame[hem-25:hem-12,205:435].max(axis=2)<132
    spans=[]
    for row in skirt:
        at=np.flatnonzero(row)+205
        group=max(np.split(at,np.where(np.diff(at)>1)[0]+1),key=len)
        spans.append((group[0],group[-1]))
    left,right=np.median(spans,axis=0)
    rgb=frame[200:275,270:373].astype(np.int16)
    red,green,blue=rgb.transpose(2,0,1)
    y,x=np.where((green-red>35)&(blue-red>40)&(blue>75))
    foreground=np.max(np.abs(frame[880:940].astype(np.int16)-BG),axis=2)>23
    shoes=[]
    for l,r in ((230,320),(320,411)):
        shoe_y,shoe_x=np.where(foreground[:,l:r])
        shoes.append([float((shoe_x.min()+shoe_x.max())/2+l),int(shoe_y.max()+880)])
    return {"hem_y":hem,"hem_center_x":float((left+right)/2),"hem_width":float(right-left+1),
            "ribbon_xy":[float(np.median(x)+270),float(np.median(y)+200)],"shoes_xy":shoes}


def image_panels(frames,art,i):
    a,b=references(i/FPS)
    return ((f"前の基準　{NAMES[a]}",art[a]),
            ("現行モデル v1　Cubism Core",Image.fromarray(frames[i])),
            (f"次の基準　{NAMES[b]}",art[b]))


def movie(out,frames,art,times):
    codec=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
           "-pixel_format","rgb24","-video_size","1440x800","-framerate",str(FPS),
           "-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
           "-movflags","+faststart",str(out/"shift-art-comparison.mp4")]
    with subprocess.Popen(codec,stdin=subprocess.PIPE) as encoder:
        for index,time in enumerate(times):
            canvas=Image.new("RGB",(1440,800),BG)
            draw=ImageDraw.Draw(canvas)
            display_label(draw,14,3,f"瀬尾凪「左右の重心移動」 現行v1と原画v3　{time:.3f}秒",22)
            for col,(title,img) in enumerate(image_panels(frames,art,index)):
                x=col*480
                display_label(draw,x+15,35,title,18)
                tile=img.crop((105,0,535,960)).resize((310,692),Image.Resampling.LANCZOS)
                canvas.paste(tile,(x+85,59))
            for x in (479,959):
                draw.line((x,35,x,751),fill=(184,190,204),width=2)
            display_label(draw,14,772,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            encoder.stdin.write(canvas.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoding failed")


def issues(out,frames,art,cases,name):
    canvas=Image.new("RGB",(1030,921),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,14,7,"左＝前の原画　中央＝現行モデル　右＝次の原画",22)
    for row,(i,crop,message,boxes) in enumerate(cases):
        top=42+row*288
        display_label(draw,14,top,f"{i/FPS:.3f}秒　{message}",18)
        for col,(title,img) in enumerate(image_panels(frames,art,i)):
            x=col*341+30
            display_label(draw,x,top+25,title,15)
            canvas.paste(img.crop(crop),(x,top+47))
            if col==1:
                for x0,y0,x1,y1 in boxes:
                    draw.rectangle((x+x0-crop[0],top+47+y0-crop[1],
                                    x+x1-crop[0],top+47+y1-crop[1]),
                                   outline=(201,80,34),width=2)
    canvas.save(out/name)


def pose_sheet(out,art,model):
    canvas=Image.new("RGB",(1450,945),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,14,7,"決め姿勢の裾と接地　上段＝原画v3　下段＝現行v1",22)
    guide=(191,74,25)
    for j,(a,b) in enumerate(zip(art,model)):
        x=j*290
        display_label(draw,x+12,40,f"{PINS[j]:.2f}秒　{NAMES[j]}",18)
        for y,im in ((70,a),(504,Image.fromarray(b))):
            tile=im.crop((108,0,532,960)).resize((186,421),Image.Resampling.LANCZOS)
            canvas.paste(tile,(x+13,y))
            info=stats(im)
            hem=y+round(info["hem_y"]*421/960)
            floor=y+round(max(y for _,y in info["shoes_xy"])*421/960)
            draw.line((x+48,hem,x+191,hem),fill=guide,width=1)
            draw.line((x+79,floor,x+142,floor),fill=guide,width=1)
            display_label(draw,x+188,hem-9,f"裾 {info['hem_y']}",14)
            display_label(draw,x+188,floor-9,f"靴底 {max(y for _,y in info['shoes_xy'])}",14)
    canvas.save(out/"shift-key-poses.png")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("work","cubism","javac"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    runtime=MODEL/"runtime"/MODEL.name
    motion=json.loads((runtime/"shift.motion3.json").read_text(encoding="utf-8"))
    duration=motion["Meta"]["Duration"]
    times=[i/FPS for i in range(round(duration*FPS)+1)]
    values=[sample(motion["Curves"][0],t) for t in times+list(PINS)]
    subprocess.run([str(args.javac),"--release","17","-cp",str(args.cubism/"lib/Live2DCubismCore.jar"),
                    "-d",str(work),str(MODEL/"source/RenderComparison.java")],check=True)
    frames=render(runtime,[{"ParamNagiArtPose":v} for v in values],work,work,args.cubism,"shift")
    art=[art_frame(name) for name in FILES]
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    n=len(times)
    current=frames[:n]
    pins=frames[n:]
    pin_stats=[{"pose":name,"time":time,"art":stats(a),"model":stats(b)}
               for name,time,a,b in zip(FILES,PINS[:5],art,pins)]
    core_stats=[stats(frame) for frame in current]
    report={"fps":FPS,"rendered_frames":n,"motion_duration":duration,"keys":pin_stats,
            "key_samples":[{"time":t,"max_difference_from_opening_idle":
                            int(np.max(abs(frame.astype(np.int16)-current[0])))}
                           for t,frame in zip(PINS,pins)],
            "frames":[{"time":t,"pose":v,**m} for t,v,m in zip(times,values,core_stats)],
            "detail_frames":[{"time":f/FPS,"boxes":boxes} for f,_,_,boxes in CASES]}
    (out/"shift-art-audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    pose_sheet(out,art,pins[:5])
    issues(out,current,art,CASES[:3],"shift-art-entry-and-left.png")
    issues(out,current,art,CASES[3:],"shift-art-center-and-return.png")
    movie(out,current,art,times)


if __name__=="__main__":
    main()
