"""Compare the v3 and v4 bow, and verify the unchanged lower body."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT.with_name("nagi-fullbody-new-art-v3-bow-rig-v3")
SHARED = ROOT.with_name("nagi-fullbody-new-art-v3-bow-rig-v1")
spec = spec_from_file_location("bow_v1_preview", SHARED/"source/compare_bow.py")
base = module_from_spec(spec)
spec.loader.exec_module(base)

FPS = 60
FRAMES = 161
COLLAR_SAMPLES = (34,36,38)
WIDTH_SAMPLES = (0,14,18,26,36,48,74)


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
               str(output/"bow-v3-v4-before-after.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for i,(old,new) in enumerate(zip(before,after)):
            sheet = Image.new("RGB",(1440,800),base.BG)
            draw = ImageDraw.Draw(sheet)
            base.display_label(draw,16,5,f"瀬尾凪「お礼」　{i/FPS:.3f}秒　｜　全身と拡大",22)
            base.display_label(draw,16,34,"修正前 v3")
            base.display_label(draw,736,34,"修正後 v4")
            base.panel(sheet,Image.fromarray(old),(5,61))
            base.panel(sheet,Image.fromarray(new),(725,61))
            draw.line((719,34,719,771),fill=(184,190,204),width=2)
            base.display_label(draw,16,777,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            process.stdin.write(sheet.tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Could not encode the video")


def details(output,before,after,frames,crop,title,filename):
    width,height=crop[2]-crop[0],crop[3]-crop[1]
    panel=Image.new("RGB",(len(frames)*(width+24)+16,2*height+88),base.BG)
    draw=ImageDraw.Draw(panel)
    base.display_label(draw,16,4,title+"　上段＝v3　下段＝v4",21)
    for column,frame in enumerate(frames):
        x=16+column*(width+24)
        base.display_label(draw,x,36,f"{frame/FPS:.3f}秒",17)
        for row,sample in enumerate((before,after)):
            panel.paste(Image.fromarray(sample[frame]).crop(crop),(x,63+row*(height+12)))
    panel.save(output/filename)


def silhouette_widths(frame):
    # Core's fixed 640 x 960 camera; measure contours relative to crown,
    # then the shoulder-height and upper-torso-height silhouette bands.
    alpha_proxy=np.max(abs(frame.astype(np.int16)-base.BG),axis=2)>23
    crown=np.flatnonzero(alpha_proxy.any(axis=1))[0]
    result=[]
    for lo,hi in ((crown+33,crown+83),(212,244),(244,300)):
        spans=[np.ptp(cols)+1 for row in alpha_proxy[lo:hi] if len(cols:=np.flatnonzero(row))]
        result.append(float(np.median(spans)))
    return result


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
    before = base.render(old,rows,work,work,cubism,"v3")
    after = base.render(runtime,rows,work,work,cubism,"v4")
    changed = []
    for i,(a,b) in enumerate(zip(before,after)):
        mask = np.any(a!=b,axis=2)
        if mask.any():
            if i not in range(10,74) or mask[358:].any():
                raise ValueError(f"Pixels outside the entry edit at time {i/FPS:.3f}")
            changed.append({"time":round(i/FPS,3),"pixel_count":int(mask.sum())})
    if not changed or not np.array_equal(after[0],after[-1]):
        raise ValueError("Expected an entry difference and a return to idle")
    hems = [base.skirt_hem_y(frame) for frame in after]
    if hems != [base.skirt_hem_y(frame) for frame in before]:
        raise ValueError("The skirt hem moved")
    output = ROOT/"preview"
    output.mkdir(exist_ok=True)
    details(output,before,after,COLLAR_SAMPLES,(194,178,434,354),"襟・リボンと画面左の後ろ髪","bow-v3-v4-collar-hair.png")
    details(output,before,after,WIDTH_SAMPLES[:5],(182,40,458,356),"入りの頭・肩・上半身の幅","bow-v3-v4-entry-width.png")
    encode(output,before,after)
    report = {"core_samples_at_60_fps":int(verify.strip().splitlines()[-1]),
              "motion_matches_v3":True,"below_upper_body_matches_v3":True,
              "hem_matches_v3_all_frames":True,"hem_y_range":[min(hems),max(hems)],
              "silhouette_widths":[{"time":i/FPS,"v3":silhouette_widths(before[i]),
                                    "v4":silhouette_widths(after[i])} for i in WIDTH_SAMPLES],
              "terminal_matches_idle":True,"changed_samples":changed}
    (output/"bow-v4-verification.json").write_text(
        json.dumps(report,indent=2)+"\n",encoding="utf-8")
    for suffix in (".cmo3",".can3"):
        shutil.copyfile(work/(ROOT.name+suffix),ROOT/(ROOT.name+suffix))


if __name__=="__main__":
    main()
