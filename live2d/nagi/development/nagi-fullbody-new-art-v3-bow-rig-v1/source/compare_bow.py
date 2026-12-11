"""Render the previous and the revised bow in the same Core camera."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / "nagi-fullbody-new-art-v1"
AUDIT = ROOT.parent / "nagi-fullbody-new-art-v3-bow-comparison"
sys.path.insert(0,str(AUDIT))
from compare_bow import BG, art_frame, bounds, display_label, render, sample, skirt_hem_y

DETAIL = ((58,(220,144,420,334)),(60,(220,144,420,334)),
          (62,(220,144,420,334)),(126,(175,315,465,570)),
          (128,(175,315,465,570)),(130,(175,315,465,570)))
KEY_ART = ("idle","bow-01","bow-02","bow-03","bow-04")
KEY_OLD = (0,.43,.80,1.24,1.93)
KEY_NEW = (0,13,24,37,58)
NAMES = ("待機","お礼01","お礼02","お礼03","お礼04")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def package(work):
    runtime = ROOT/"runtime"
    runtime.mkdir(exist_ok=True)
    texture = sorted(work.glob("texture_*.png"),key=lambda file:int(file.stem.split("_")[-1]))
    if not texture:
        raise ValueError("No exported texture atlases")
    for file in (*texture,work/(ROOT.name+".moc3"),work/"bow.motion3.json"):
        shutil.copyfile(file,runtime/file.name)
    model = {"Version":3,"FileReferences":{"Moc":ROOT.name+".moc3",
             "Textures":[file.name for file in texture],
             "Motions":{"Bow":[{"File":"bow.motion3.json","FadeInTime":0,"FadeOutTime":0}]}},
             "Groups":[],"HitAreas":[]}
    (runtime/(ROOT.name+".model3.json")).write_text(json.dumps(model,indent=2)+"\n",encoding="utf-8")
    return runtime


def panel(draw,image,placement):
    x,y = placement
    full = image.crop((58,0,582,960)).resize((389,712),Image.Resampling.LANCZOS)
    zoom = image.crop((170,58,470,615)).resize((312,580),Image.Resampling.LANCZOS)
    draw.paste(full,(x,y))
    draw.paste(zoom,(x+395,y+71))


def movie(output,old,new,times):
    command = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
               "-pix_fmt","rgb24","-video_size","1440x800","-framerate","60","-i","-",
               "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
               str(output/"bow-before-after.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for a,b,when in zip(old,new,times):
            sheet = Image.new("RGB",(1440,800),BG)
            draw = ImageDraw.Draw(sheet)
            display_label(draw,16,5,f"瀬尾凪「お礼」 {when:0.3f}秒　｜　全身と拡大",22)
            display_label(draw,16,34,"修正前　新規全身モデルv1")
            display_label(draw,736,34,"修正後　原画v3・お礼モーション試作")
            panel(sheet,Image.fromarray(a),(5,61))
            panel(sheet,Image.fromarray(b),(725,61))
            draw.line((719,34,719,771), fill=(184,190,204),width=2)
            display_label(draw,16,777,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            process.stdin.write(sheet.tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg export failed")


def detail(output,old,new):
    panel = Image.new("RGB",(1500,830),BG)
    draw = ImageDraw.Draw(panel)
    display_label(draw,12,6,"「お礼」途中姿勢の比較　左＝修正前　右＝修正後",22)
    for number,(frame,crop) in enumerate(DETAIL):
        col,row = number%3,number//3
        x,y = col*500,row*390+42
        display_label(draw,x+10,y,f"{frame/60:.3f}秒　"+("目元・襟" if row==0 else "袖口・手"),17)
        for index,sequence in enumerate((old,new)):
            tile = Image.fromarray(sequence[frame]).crop(crop)
            tile = tile.resize((241,round(tile.height*241/tile.width)),Image.Resampling.LANCZOS)
            panel.paste(tile,(x+index*248+3,y+27))
    panel.save(output/"bow-detail-frames.png")


def key_check(output,old,new):
    panel = Image.new("RGB",(1400,833),BG)
    draw = ImageDraw.Draw(panel)
    display_label(draw,14,7,"裾と脚の比較　上段＝修正前　中段＝原画v3　下段＝修正後",22)
    measured = []
    for index,name in enumerate(KEY_ART):
        art = art_frame(name)
        prior = Image.fromarray(old[index])
        update = Image.fromarray(new[index])
        measured.append({"pose":name,"old_time_s":KEY_OLD[index],"new_time_s":KEY_NEW[index]/30,
                         "old_hem_y":skirt_hem_y(prior),"v3_art_hem_y":skirt_hem_y(art),
                         "new_hem_y":skirt_hem_y(update)})
        if abs(measured[-1]["new_hem_y"]-measured[-1]["v3_art_hem_y"])>1:
            raise ValueError(f"Skirt hem differs from v3 at {name}")
        x = index*280
        display_label(draw,x+12,41,NAMES[index],17)
        for row,frame in enumerate((prior,art,update)):
            tile = frame.crop((190,357,450,935)).resize((112,249),Image.Resampling.LANCZOS)
            panel.paste(tile,(x+84,65+row*254))
    panel.save(output/"bow-hem-art-comparison.png")
    return measured


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("work","cubism","javac"):
        parser.add_argument(argument,type=Path)
    args = parser.parse_args()
    work,cubism = args.work.resolve(),args.cubism
    old_runtime = OLD/"runtime"/OLD.name
    runtime = package(work)
    before = read(old_runtime/"bow.motion3.json")
    after = read(runtime/"bow.motion3.json")
    manifest = read(work/"frames.json")
    keys = manifest["frames"]
    fps = manifest["fps"]
    times = [i/60 for i in range(161)]
    before_values = [sample(before["Curves"][0],t) for t in times+list(KEY_OLD)]
    after_values = [int(sample(after["Curves"][0],t)) for t in times]
    expected = [keys[i*fps//60] for i in range(len(times))]
    if after_values != expected:
        raise ValueError("The motion does not hold the authored drawing at every sample")
    after_values.extend(keys[index] for index in KEY_NEW)
    output = ROOT/"preview"
    output.mkdir(exist_ok=True)
    core = cubism/"lib/Live2DCubismCore.jar"
    subprocess.run([str(args.javac),"--release","17","-cp",str(core),"-d",str(work),
                    str(ROOT/"source/VerifyBow.java"),
                    str(OLD/"source/RenderComparison.java")],check=True)
    values = work/"bow-selector.txt"
    values.write_text("".join(f"{value}\n" for value in after_values),encoding="ascii")
    result = subprocess.check_output([str(cubism/"jre/bin/java.exe"),
             f"-Djava.library.path={cubism/'dll64'}","-cp",f"{work};{core}","VerifyBow",
             str(runtime/(ROOT.name+".moc3")),str(values)],text=True)
    old = render(old_runtime,[{"ParamNagiArtPose":value} for value in before_values],
                 work,work,cubism,"old-bow")
    new = render(runtime,[{"ParamNagiBowFrame":value} for value in after_values],
                 work,work,cubism,"new-bow")
    n = len(times)
    if not np.array_equal(new[0],new[n-1]):
        raise ValueError("Terminal drawing differs from the opening idle")
    measured = key_check(output,old[n:],new[n:])
    detail(output,old,new)
    movie(output,old[:n],new[:n],times)
    sole_y = [bounds(frame,235,405,880)[3] for frame in new[:n]]
    report = {"playback_samples_at_60_fps":n,"authored_frames_at_30_fps":len(keys),
              "core_samples_including_keys":int(result.strip().splitlines()[-1]),
              "single_opaque_drawing_per_sample":True,"terminal_matches_idle":True,
              "sole_y_range":[min(sole_y),max(sole_y)],"key_poses":measured}
    (output/"bow-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
