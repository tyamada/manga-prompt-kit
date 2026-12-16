"""Export and compare the revised Explain motion with its six source drawings."""
import argparse
import json
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
import uuid
from zipfile import ZIP_DEFLATED, ZipFile

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v161/source"))
import verify_v161 as previous


OLD = "nagi-fullbody-new-art-v3-tracking-v161"
NEW = "nagi-fullbody-new-art-v3-tracking-v162"
PANEL = (1440, 806)
UPPER = (107, 191, 307, 448)
FULL = (60, 30, 565, 935)
BG, INK = previous.BG, previous.INK


def package(base, work, output):
    runtime = output/"runtime"
    copytree(base, runtime, dirs_exist_ok=True, ignore=lambda path, names: [n for n in names if n.startswith(OLD)])
    model = previous.read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    previous.write(runtime/f"{NEW}.model3.json",model)
    vts = previous.read(base/f"{OLD}.vtube.json")
    vts["Name"] = vts["Name"].removesuffix("161")+"162"
    vts["ModelID"] = uuid.uuid5(uuid.NAMESPACE_DNS,NEW).hex
    vts["FileReferences"]["Model"] = f"{NEW}.model3.json"
    previous.write(runtime/f"{NEW}.vtube.json",vts)
    for name in [f"{NEW}.moc3", *model["FileReferences"]["Textures"]]:
        copy2(work/name,runtime/name)
    with ZipFile(output/f"{NEW}-VTS.zip","w",ZIP_DEFLATED,compresslevel=4) as archive:
        for path in sorted(runtime.rglob("*")):
            if path.is_file():
                archive.write(path,Path(NEW)/path.relative_to(runtime))
    return runtime


def draw(pen, xy, label, size):
    pen.text(xy,label,font=previous.font(size),fill=INK)


def compose(image):
    bg = Image.new("RGBA",image.size,(244,245,248,255))
    bg.alpha_composite(image)
    return bg.convert("RGB")


def edge(alpha):
    mask = np.uint8(np.asarray(alpha)>127)
    return (mask != cv2.erode(mask,np.ones((3,3),np.uint8)))


def idle_sheet(registration, directory, out):
    with Image.open(directory/"idle.png") as image:
        idle = image.convert("RGBA")
    canvas = Image.new("RGB",(1560,900),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(20,12),"瀬尾凪「説明」  待機原画との位置合わせ",27)
    draw(pen,(20,50),"640 × 960 px  |  青緑  動作原画  ・  朱  待機原画  |  関節点は目視の推定位置",18)
    for i,(key,info) in enumerate(registration.items()):
        f = int(key)
        at = 14 + i*258
        with Image.open(directory/f"explain-{f:03}.png") as image:
            frame = image.convert("RGBA")
        overlay = Image.blend(compose(idle),compose(frame),.66)
        rgb = np.array(overlay)
        rgb[edge(idle.getchannel("A"))] = [204,82,62]
        rgb[edge(frame.getchannel("A"))] = [0,126,130]
        combined = Image.fromarray(rgb)
        marks = ImageDraw.Draw(combined)
        for color,joints,feet in (
                ("#007e82",info["drawing_joints_xy"],info["registered"]["feet_xy"]),
                ("#cc523e",info["idle_joints_xy"],info["idle"]["feet_xy"])):
            marks.line([tuple(joint) for joint in joints],fill=color,width=2)
            for x,y in (*joints,*feet):
                marks.ellipse((x-4,y-4,x+4,y+4),outline=color,width=2)
        marks.line((226,920,409,920),fill="#5e7785",width=1)
        draw(pen,(at+6,82),f"{f/30:.3f}秒  F{f:03}",19)
        previous.fitted(canvas,combined,(at,107,246,482),FULL)
        previous.fitted(canvas,combined,(at,603,246,190),(115,197,309,497))
        soles = info["registered"]["feet_xy"]
        draw(pen,(at+3,817),f"靴底 Y {soles[0][1]} / {soles[1][1]} px",14)
    draw(pen,(20,860),"瀬尾凪 / こまいろ日和 / CC BY 4.0",16)
    canvas.save(out,quality=95,subsampling=0)


def reference_sheet(registration, directory, before, after, out):
    canvas = Image.new("RGB",(1476,65+273*len(registration)+31),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(18,9),"瀬尾凪「説明」  時刻指定原画とv161・v162",28)
    draw(pen,(18,43),"重ね合わせの輪郭  |  青緑 原画 ・ 朱 モデル  |  同じ座標と倍率",18)
    for i,key in enumerate(registration):
        f = int(key)
        y = 73 + i*273
        with Image.open(directory/f"explain-{f:03}.png") as image:
            art = compose(image.convert("RGBA"))
        first, second = Image.fromarray(before[f]),Image.fromarray(after[f])
        for j,(name,image) in enumerate((
                (f"{f/30:.3f}秒 原画",art),("v161",first),("v162",second),
                ("原画とv161",previous.outline(art,first)),("原画とv162",previous.outline(art,second)))):
            x = 16 + j*291
            draw(pen,(x,y),name,17)
            previous.fitted(canvas,image,(x,y+24,281,235),UPPER)
        pen.line((15,y+263,1460,y+263),fill="#c4cdd8")
    draw(pen,(18,canvas.height-24),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(out,quality=95,subsampling=0)


def board(before, after, f):
    canvas = Image.new("RGB",PANEL,BG)
    pen = ImageDraw.Draw(canvas)
    t = (f-previous.EXPLAIN_START)/30
    draw(pen,(20,10),f"瀬尾凪「説明」  {t:.3f}秒" if t>=0 else "瀬尾凪「説明」  動作前の待機",29)
    draw(pen,(20,48),"左 v161  /  右 v162  |  全身・右腕の拡大",19)
    for i,data in enumerate((before,after)):
        x = 16+i*715
        image = Image.fromarray(data[f])
        previous.fitted(canvas,image,(x,89,382,672),FULL)
        previous.fitted(canvas,image,(x+375,166,315,500),UPPER)
    draw(pen,(20,778),"瀬尾凪 / こまいろ日和 / CC BY 4.0  |  VOICEVOX:波音リツ",17)
    return canvas


def video(path, voice, before, after):
    start,end = previous.VIDEO_START,previous.VIDEO_END
    ffmpeg = [
        "ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{PANEL[0]}x{PANEL[1]}",
        "-r","30","-i","-","-ss",str(start/30),"-i",str(voice),"-map","0:v","-map","1:a",
        "-t",str((end-start)/30),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","160k","-movflags","+faststart",str(path),
    ]
    with subprocess.Popen(ffmpeg,stdin=subprocess.PIPE) as encoder:
        for f in range(start,end):
            encoder.stdin.write(board(before,after,f).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def step_errors(seq):
    region = np.asarray(seq[:,218:448,107:307],dtype=np.int16)
    return np.abs(np.diff(region,axis=0)).mean(axis=(1,2,3))


def main(args):
    runtime = package(args.base,args.work,args.output)
    assert all((runtime/"motions"/m.name).read_bytes()==m.read_bytes() for m in (args.base/"motions").glob("*.json"))
    raw = previous.render_explain(runtime,args.work/"explain-audit",args.work,args.cubism)
    original = previous.load_frames(args.standalone)
    # The motion holds several revised cels before the return.
    exposure_frames = range(16,57)
    changes = previous.bounds(original,raw)
    assert set(changes) <= set(exposure_frames), changes
    assert all(104<=l<=r<=303 and 208<=t<=b<=453 for l,t,r,b in changes.values()), changes
    assert np.array_equal(raw[0],raw[-1])
    assert np.array_equal(raw[:,800:],original[:,800:])

    preview = args.output/"preview"
    directory = preview/"registered-art"
    registration = previous.read(preview/"registration.json")
    assert {int(k) for k in registration} <= set(changes)
    idle_sheet(registration,directory,preview/"explain-idle-joints-overlay.jpg")
    reference_sheet(registration,directory,original,raw,preview/"explain-six-keys-overlay.jpg")
    metric = {}
    for key in registration:
        f = int(key)
        with Image.open(directory/f"explain-{f:03}.png") as image:
            art = compose(image.convert("RGBA"))
        metric[key] = [previous.stat(art,Image.fromarray(seq[f]),UPPER) for seq in (original,raw)]

    timings = previous.schedule(runtime)
    (args.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario = previous.previous.preview_runtime.render(runtime,timings,args.work/"compare",
                                args.work,args.cubism,"continuity-v162")
    old_scenario = previous.load_frames(args.continuity)
    scenario_diff = previous.bounds(old_scenario,scenario)
    assert set(scenario_diff) <= {previous.EXPLAIN_START+f for f in exposure_frames}, scenario_diff
    assert np.array_equal(old_scenario[:,800:],scenario[:,800:])
    video(preview/"v161-v162-explain-wave-ritsu.mp4",args.voice,old_scenario,scenario)
    before_steps, after_steps = map(step_errors,(original,raw))
    continuity = {"before": np.round(before_steps[15:43],3).tolist(),
                  "after": np.round(after_steps[15:43],3).tolist()}
    previous.write(preview/"verification.json",{
        "fps":30,"standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":changes,"scenario_changed_bounds":scenario_diff,
        "art_metrics":{"roi":UPPER,"before_and_after":metric},
        "adjacent_frame_mean_rgb_difference":continuity,
        "feet_pixels_identical":True,"idle_end_equals_start":True,"motion_files_identical":True,
        "audio_excerpt_start_s":previous.VIDEO_START/30,"gesture_start_s":previous.EXPLAIN_START/30,
    })
    print(metric,continuity,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
