"""Verify the local hem repair and render same-camera v1/v2 previews."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PRIOR=ROOT.with_name("nagi-fullbody-new-art-v3-shift-rig-v1")
AUDIT=ROOT.with_name("nagi-fullbody-new-art-v3-shift-comparison")
RECHECK=ROOT.with_name("nagi-fullbody-new-art-v3-shift-rig-v1-comparison")
sys.path[:0]=[str(AUDIT),str(RECHECK)]
from audit_shift import BG, display_label, render, sample, stats
from recheck_shift import hem_skin

FPS=60
DETAILS=(120,122,124,126,128)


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
             str(out/"shift-v1-v2-before-after.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
        for i,(a,b) in enumerate(zip(before,after)):
            canvas=Image.new("RGB",(1440,800),BG)
            draw=ImageDraw.Draw(canvas)
            display_label(draw,18,5,f"瀬尾凪「左右の重心移動」　{i/FPS:.3f}秒　｜　全身と裾の拡大",22)
            for j,(title,item) in enumerate((("修正前 v1",a),("修正後 v2",b))):
                x=j*720
                display_label(draw,x+16,35,title,19)
                image=Image.fromarray(item)
                full=image.crop((85,0,555,960)).resize((347,708),Image.Resampling.LANCZOS)
                zoom=image.crop((240,471,396,567)).resize((328,202),Image.Resampling.NEAREST)
                canvas.paste(full,(x+15,61))
                canvas.paste(zoom,(x+368,283))
            draw.line((719,35,719,766),fill=(184,190,204),width=2)
            display_label(draw,16,775,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            enc.stdin.write(canvas.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("FFmpeg failed")


def details(out,before,after):
    canvas=Image.new("RGB",(1400,505),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,15,5,"裾中央の切れ込み　上段＝v1　下段＝v2",23)
    for j,i in enumerate(DETAILS):
        x=j*280
        display_label(draw,x+12,38,f"{i/FPS:.3f}秒",17)
        for k,frames in enumerate((before,after)):
            im=Image.fromarray(frames[i]).crop((262,489,374,576))
            canvas.paste(im.resize((255,198),Image.Resampling.NEAREST),(x+12,66+k*214))
    canvas.save(out/"shift-v1-v2-hem-detail.png")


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
        raise ValueError("Motion timing differs from v1")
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
    before=render(previous,rows,work,work,cubism,"shift-v1")
    after=render(runtime,rows,work,work,cubism,"shift-v2")
    changes=[]
    notch=[]
    hems=[]
    for i,(a,b) in enumerate(zip(before,after)):
        different=np.any(a!=b,axis=2)
        if different.any():
            if i not in range(122,132) or different[:529].any() or different[546:].any() \
                    or different[:,:298].any() or different[:,346:].any():
                raise ValueError(f"Pixels outside the hem at {i/FPS:.3f}")
            changes.append({"time_seconds":i/FPS,"pixel_count":int(different.sum())})
        before_stats,after_stats=stats(a),stats(b)
        if before_stats["hem_y"]!=after_stats["hem_y"] or before_stats["shoes_xy"]!=after_stats["shoes_xy"]:
            raise ValueError(f"The feet or overall hem moved at {i/FPS:.3f}")
        hems.append(after_stats["hem_y"])
        if i in DETAILS:
            notch.append({"time_seconds":i/FPS,"v1":hem_skin(a),"v2":hem_skin(b)})
    if not changes or not all(np.array_equal(after[0],frame) for frame in after[186:]):
        raise ValueError("Expected a local repair and a return to idle")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    data={"core_frames_verified":int(check.strip().splitlines()[-1]),"motion_matches_v1":True,
          "hem_and_shoes_match_v1_all_frames":True,"hem_y_range":[min(hems),max(hems)],
          "idle_matches_from_3_10":True,"local_skin_top":notch,"changed_samples":changes}
    (out/"shift-v2-verification.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    details(out,before,after)
    video(out,before,after)
    for suffix in (".cmo3",".can3"):
        shutil.copyfile(work/(ROOT.name+suffix),ROOT/(ROOT.name+suffix))


if __name__=="__main__":
    main()
