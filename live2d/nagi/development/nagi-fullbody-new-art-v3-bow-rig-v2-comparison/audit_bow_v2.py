"""Compare the v2 bow with the v3 reference drawings at 60 fps."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
MODEL = ROOT.with_name("nagi-fullbody-new-art-v3-bow-rig-v2")
BASE = ROOT.with_name("nagi-fullbody-new-art-v3-bow-comparison")
sys.path.insert(0,str(BASE))
from compare_bow import BG, art_frame, bounds, display_label, render, sample, skirt_hem_y

FPS = 60
ANCHORS = ((0,0),(8,0),(26,1),(48,2),(74,3),(92,3),(116,4),(142,0),(160,0))
FILES = ("idle","bow-01","bow-02","bow-03","bow-04")
NAMES = ("待機","お礼01","お礼02","お礼03","お礼04")
# Boxes are in the shared 640 x 960 Core camera.
LOWER = (177,326,463,593)
UPPER = (177,140,463,408)
CASES = (
    (14,LOWER,"前腕袖の暗い横帯",((198,387,260,455),(380,387,442,455))),
    (36,UPPER,"襟と後ろ髪の薄い境界",((198,265,248,373),(271,187,372,248))),
    (62,UPPER,"襟脇の影と画面左の後ろ髪",((198,275,250,387),(270,225,372,285))),
    (104,UPPER,"起き上がりの襟とあご脇",((259,215,379,287),)),
    (128,LOWER,"前腕袖の薄い段と裾上のひだ",((205,396,274,455),(365,396,437,455),(270,381,373,529))),
    (132,LOWER,"髪の毛先とひだの線",((186,329,227,377),(414,329,453,377),(264,367,377,527))),
    (140,LOWER,"待機直前に残る袖の横線",((190,396,258,452),(385,396,451,452))),
    (142,LOWER,"待機に復帰",()),
)


def refs(frame):
    keys = [at for at,_ in ANCHORS]
    position = bisect_right(keys,frame)-1
    if frame == ANCHORS[position][0]:
        return (ANCHORS[position][1],)*2
    return ANCHORS[position][1],ANCHORS[position+1][1]


def frames_for(images, art, frame):
    before,after = refs(frame)
    return ((f"前の基準原画　{NAMES[before]}",art[before]),
            ("お礼 v2　Cubism Core",Image.fromarray(images[frame])),
            (f"次の基準原画　{NAMES[after]}",art[after]))


def movie(out, images, art):
    command = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
               "-pixel_format","rgb24","-video_size","1440x800","-framerate",str(FPS),
               "-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
               "-movflags","+faststart",str(out/"bow-v2-art-comparison.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for frame in range(len(images)):
            panel = Image.new("RGB",(1440,800),BG)
            draw = ImageDraw.Draw(panel)
            display_label(draw,16,3,f"瀬尾凪「お礼」 v2 と原画v3　{frame/FPS:.3f}秒",22)
            for col,(label,image) in enumerate(frames_for(images,art,frame)):
                x=col*480
                display_label(draw,x+12,35,label,19)
                tile=image.crop((105,0,535,960)).resize((310,692),Image.Resampling.LANCZOS)
                panel.paste(tile,(x+85,59))
            for x in (479,959):
                draw.line((x,35,x,751),fill=(184,190,204),width=2)
            display_label(draw,16,771,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            process.stdin.write(panel.tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg export failed")


def details(out, images, art, cases, name):
    panel = Image.new("RGB",(1040,1320),BG)
    draw = ImageDraw.Draw(panel)
    display_label(draw,12,4,"左＝前の原画　中央＝お礼v2　右＝次の原画",22)
    for row,(frame,crop,issue,boxes) in enumerate(cases):
        y=row*317+38
        display_label(draw,12,y,f"{frame/FPS:.3f}秒　{issue}",19)
        for col,(label,image) in enumerate(frames_for(images,art,frame)):
            x=col*346+25
            display_label(draw,x,y+24,label,15)
            panel.paste(image.crop(crop),(x,y+46))
            if col==1:
                for left,top,right,bottom in boxes:
                    draw.rectangle((x+left-crop[0],y+46+top-crop[1],
                                    x+right-crop[0],y+46+bottom-crop[1]),
                                   outline=(207,83,28),width=2)
    panel.save(out/name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work","cubism","javac"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    work=args.work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    cubism=args.cubism
    runtime=MODEL/"runtime"
    motion=json.loads((runtime/"bow.motion3.json").read_text(encoding="utf-8"))
    subprocess.run([str(args.javac),"--release","17","-cp",str(cubism/"lib/Live2DCubismCore.jar"),
                    "-d",str(work),str(ROOT.with_name("nagi-fullbody-new-art-v1")/"source/RenderComparison.java")],
                   check=True)
    values=[sample(motion["Curves"][0],i/FPS) for i in range(161)]
    images=render(runtime,[{"ParamNagiBowFrame":val} for val in values],
                  work,work,cubism,"bow-v2-art")
    art=[art_frame(name) for name in FILES]
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    details(out,images,art,CASES[:4],"bow-v2-art-entry-and-bow.png")
    details(out,images,art,CASES[4:],"bow-v2-art-return.png")
    movie(out,images,art)
    hem=[skirt_hem_y(frame) for frame in images]
    soles=[bounds(frame,235,405,880)[3] for frame in images]
    report={
        "fps":FPS,
        "rendered_frames":len(images),
        "sole_y_range":[min(soles),max(soles)],
        "hem_y_range":[min(hem),max(hem)],
        "idle_matches_from_frame_142":all(np.array_equal(images[0],f) for f in images[142:]),
        "key_poses":[{"pose":FILES[key],"time":i/FPS,
                      "art_hem_y":skirt_hem_y(art[key]),"core_hem_y":hem[i]}
                     for i,key in (ANCHORS[j] for j in (0,2,3,4,6))],
        "frames":[{"time":i/FPS,"cel":int(val),"reference_drawings":[FILES[j] for j in refs(i)],
                   "hem_y":hem[i],"sole_y":soles[i]} for i,val in enumerate(values)],
        "detail_frames":[{"time":i/FPS,"roi_boxes":boxes} for i,_,_,boxes in CASES],
    }
    (out/"bow-v2-art-audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
