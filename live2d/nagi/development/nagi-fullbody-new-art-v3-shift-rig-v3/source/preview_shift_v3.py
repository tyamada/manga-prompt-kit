"""Verify the hand-only repair and render same-camera v2/v3 previews."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PRIOR=ROOT.with_name("nagi-fullbody-new-art-v3-shift-rig-v2")
AUDIT=ROOT.with_name("nagi-fullbody-new-art-v3-shift-comparison")
sys.path.insert(0,str(AUDIT))
from audit_shift import BG, art_frame, display_label, render, sample, stats

FPS=60
DETAILS=(86,88,90,92,94)
HAND_CROPS=((185,450,235,570),(390,450,442,570))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def package(work):
    runtime=ROOT/"runtime"
    runtime.mkdir(exist_ok=True)
    refs=read(PRIOR/"runtime"/(PRIOR.name+".model3.json"))
    refs["FileReferences"]["Moc"]=ROOT.name+".moc3"
    for file in (ROOT.name+".moc3","shift.motion3.json",*refs["FileReferences"]["Textures"]):
        shutil.copyfile(work/file,runtime/file)
    (runtime/(ROOT.name+".model3.json")).write_text(
        json.dumps(refs,indent=2)+"\n",encoding="utf-8")
    return runtime


def video(out,before,after):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
             "-pix_fmt","rgb24","-video_size","1440x800","-framerate",str(FPS),"-i","-",
             "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
             str(out/"shift-v2-v3-before-after.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
        for i,(a,b) in enumerate(zip(before,after)):
            canvas=Image.new("RGB",(1440,800),BG)
            draw=ImageDraw.Draw(canvas)
            display_label(draw,18,5,f"瀬尾凪「左右の重心移動」　{i/FPS:.3f}秒　｜　全身と袖口・指先の拡大",22)
            for j,(title,item) in enumerate((("修正前 v2",a),("修正後 v3",b))):
                x=j*720
                display_label(draw,x+16,35,title,19)
                image=Image.fromarray(item)
                full=image.crop((85,0,555,960)).resize((347,708),Image.Resampling.LANCZOS)
                canvas.paste(full,(x+15,61))
                for k,crop in enumerate(HAND_CROPS):
                    hand=image.crop(crop).resize((140,325),Image.Resampling.BICUBIC)
                    canvas.paste(hand,(x+365+k*166,243))
            draw.line((719,35,719,766),fill=(184,190,204),width=2)
            display_label(draw,16,775,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            enc.stdin.write(canvas.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("FFmpeg failed")


def details(out,before,after):
    canvas=Image.new("RGB",(1400,660),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,15,6,"中央通過の袖口と指先　上段＝v2　下段＝v3",23)
    for j,i in enumerate(DETAILS):
        x=j*280
        display_label(draw,x+12,38,f"{i/FPS:.3f}秒",17)
        for row,frames in enumerate((before,after)):
            for side,crop in enumerate(HAND_CROPS):
                im=Image.fromarray(frames[i]).crop(crop)
                canvas.paste(im.resize((120,288),Image.Resampling.NEAREST),(x+12+side*133,65+row*296))
    canvas.save(out/"shift-v2-v3-hands-detail.png")


def artwork_comparison(out,frame):
    canvas=Image.new("RGB",(880,390),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,16,7,"袖口と手の参照　修正版は1.500秒の姿勢",21)
    panels=(("重心移動02",art_frame("shift-02")),("修正版 v3",Image.fromarray(frame)),
            ("重心移動03",art_frame("shift-03")))
    for j,(label,img) in enumerate(panels):
        x=j*290
        display_label(draw,x+13,42,label,17)
        for k,crop in enumerate(((179,448,237,573),(382,448,458,573))):
            tile=img.crop(crop)
            rate=2.0
            canvas.paste(tile.resize((int(tile.width*rate),int(tile.height*rate)),Image.Resampling.BICUBIC),
                         (x+3+k*132,78))
    canvas.save(out/"shift-v3-hands-art-reference.png")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=package(work)
    previous=PRIOR/"runtime"
    motion=read(runtime/"shift.motion3.json")
    if motion!=read(previous/"shift.motion3.json"):
        raise ValueError("Motion timing differs from v2")
    count=round(motion["Meta"]["Duration"]*FPS)+1
    values=[int(sample(motion["Curves"][0],i/FPS)) for i in range(count)]
    rows=[{"ParamNagiShiftFrame":v} for v in values]
    selector=work/"shift-selector.txt"
    selector.write_text("".join(f"{v}\n" for v in values),encoding="ascii")
    cubism=args.cubism
    core=cubism/"lib/Live2DCubismCore.jar"
    check=subprocess.check_output([str(cubism/"jre/bin/java.exe"),
          f"-Djava.library.path={cubism/'dll64'}","-cp",f"{work};{core}","VerifyShift",
          str(runtime/(ROOT.name+".moc3")),str(selector)],text=True)
    before=render(previous,rows,work,work,cubism,"shift-v2")
    after=render(runtime,rows,work,work,cubism,"shift-v3")
    changes=[]
    hems=[]
    for i,(a,b) in enumerate(zip(before,after)):
        different=np.any(a!=b,axis=2)
        if different.any():
            if i not in range(84,100) or different[:454].any() or different[566:].any() \
                    or different[:,231:393].any():
                raise ValueError(f"Pixels outside the cuffs and hands at {i/FPS:.3f}")
            changes.append({"time_seconds":i/FPS,"pixel_count":int(different.sum())})
        before_stats,after_stats=stats(a),stats(b)
        if before_stats["hem_y"]!=after_stats["hem_y"] or before_stats["shoes_xy"]!=after_stats["shoes_xy"]:
            raise ValueError(f"The feet or overall hem moved at {i/FPS:.3f}")
        hems.append(after_stats["hem_y"])
    if not changes or not all(np.array_equal(after[0],frame) for frame in after[186:]):
        raise ValueError("Expected a local repair and a return to idle")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    data={"core_frames_verified":int(check.strip().splitlines()[-1]),"motion_matches_v2":True,
          "hem_and_shoes_match_v2_all_frames":True,"hem_y_range":[min(hems),max(hems)],
          "idle_matches_from_3_10":True,"changed_samples":changes}
    (out/"shift-v3-verification.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    details(out,before,after)
    artwork_comparison(out,after[90])
    video(out,before,after)
    for suffix in (".cmo3",".can3"):
        shutil.copyfile(work/(ROOT.name+suffix),ROOT/(ROOT.name+suffix))


if __name__=="__main__":
    main()
