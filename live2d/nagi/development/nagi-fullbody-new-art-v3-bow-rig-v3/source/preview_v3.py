"""Verify sleeve-only edits and compare the v2 and v3 bow runtimes."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT.with_name("nagi-fullbody-new-art-v3-bow-rig-v2")
SHARED = ROOT.with_name("nagi-fullbody-new-art-v3-bow-rig-v1")
spec = spec_from_file_location("bow_v1_preview", SHARED/"source/compare_bow.py")
base = module_from_spec(spec)
spec.loader.exec_module(base)

FPS = 60
FRAMES = 161
DETAIL = (10,14,18,136,138,140)
SLEEVE = (177,355,463,550)


def package(work):
    runtime = ROOT/"runtime"
    runtime.mkdir(exist_ok=True)
    previous = PRIOR/"runtime"/(PRIOR.name+".model3.json")
    model = json.loads(previous.read_text(encoding="utf-8"))
    refs = model["FileReferences"]
    refs["Moc"] = ROOT.name+".moc3"
    for file in (refs["Moc"],*refs["Textures"],"bow.motion3.json"):
        shutil.copyfile(work/file,runtime/file)
    (runtime/(ROOT.name+".model3.json")).write_text(
        json.dumps(model,indent=2)+"\n",encoding="utf-8")
    return runtime


def encode(output,before,after):
    command = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
               "-pix_fmt","rgb24","-video_size","1440x800","-framerate",str(FPS),"-i","-",
               "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
               str(output/"bow-v2-v3-before-after.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for i,(old,new) in enumerate(zip(before,after)):
            sheet = Image.new("RGB",(1440,800),base.BG)
            draw = ImageDraw.Draw(sheet)
            base.display_label(draw,16,5,f"瀬尾凪「お礼」　{i/FPS:.3f}秒　｜　全身と拡大",22)
            base.display_label(draw,16,34,"修正前 v2")
            base.display_label(draw,736,34,"修正後 v3")
            base.panel(sheet,Image.fromarray(old),(5,61))
            base.panel(sheet,Image.fromarray(new),(725,61))
            draw.line((719,34,719,771),fill=(184,190,204),width=2)
            base.display_label(draw,16,777,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            process.stdin.write(sheet.tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Could not encode the video")


def details(output,before,after):
    panel = Image.new("RGB",(1440,980),base.BG)
    draw = ImageDraw.Draw(panel)
    base.display_label(draw,16,5,"前腕袖の陰影　上段＝v2　下段＝v3",22)
    for i,frame in enumerate(DETAIL):
        col,row = i%3,i//3
        x,y = col*480,row*470+34
        base.display_label(draw,x+10,y,f"{frame/FPS:.3f}秒",17)
        for row,frames in enumerate((before,after)):
            image = Image.fromarray(frames[frame]).crop(SLEEVE)
            image = image.resize((288,196),Image.Resampling.LANCZOS)
            panel.paste(image,(x+94,y+28+row*207))
    panel.save(output/"bow-v2-v3-sleeves.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work","cubism","javac"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    runtime = package(work)
    old = PRIOR/"runtime"
    prior_motion = json.loads((old/"bow.motion3.json").read_text(encoding="utf-8"))
    motion = json.loads((runtime/"bow.motion3.json").read_text(encoding="utf-8"))
    if motion != prior_motion:
        raise ValueError("The bow motion curve changed")
    values = [int(base.sample(motion["Curves"][0],i/FPS)) for i in range(FRAMES)]
    rows = [{"ParamNagiBowFrame":value} for value in values]
    cubism = args.cubism
    core = cubism/"lib/Live2DCubismCore.jar"
    subprocess.run([str(args.javac),"--release","17","-cp",str(core),"-d",str(work),
                    str(SHARED/"source/VerifyBow.java"),
                    str(base.OLD/"source/RenderComparison.java")],check=True)
    selector = work/"selector.txt"
    selector.write_text("".join(f"{v}\n" for v in values),encoding="ascii")
    verify = subprocess.check_output([str(cubism/"jre/bin/java.exe"),
              f"-Djava.library.path={cubism/'dll64'}","-cp",f"{work};{core}","VerifyBow",
              str(runtime/(ROOT.name+".moc3")),str(selector)],text=True)
    before = base.render(old,rows,work,work,cubism,"v2")
    after = base.render(runtime,rows,work,work,cubism,"v3")
    changed = []
    for i,(a,b) in enumerate(zip(before,after)):
        mask = np.any(a!=b,axis=2)
        if mask.any():
            # The patch ends above the registered cuffs, keeping all lower pixels.
            if (i not in range(10,26) and i not in range(132,142)) or mask[452:].any() or mask[:387].any():
                raise ValueError(f"Pixels outside the sleeve edit at time {i/FPS:.3f}")
            changed.append({"time":round(i/FPS,3),"pixel_count":int(mask.sum())})
    if not changed or not np.array_equal(after[0],after[-1]):
        raise ValueError("Expected a sleeve-only difference and a return to idle")
    hems = [base.skirt_hem_y(frame) for frame in after]
    if hems != [base.skirt_hem_y(frame) for frame in before]:
        raise ValueError("The skirt hem moved")
    output = ROOT/"preview"
    output.mkdir(exist_ok=True)
    details(output,before,after)
    encode(output,before,after)
    report = {"core_samples_at_60_fps":int(verify.strip().splitlines()[-1]),
              "motion_matches_v2":True,"cuffs_hands_and_lower_body_match_v2":True,
              "hem_matches_v2_all_frames":True,"hem_y_range":[min(hems),max(hems)],
              "terminal_matches_idle":True,"changed_samples":changed}
    (output/"bow-v3-verification.json").write_text(
        json.dumps(report,indent=2)+"\n",encoding="utf-8")
    for suffix in (".cmo3",".can3"):
        shutil.copyfile(work/(ROOT.name+suffix),ROOT/(ROOT.name+suffix))


if __name__=="__main__":
    main()
