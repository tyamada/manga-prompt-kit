"""Verify the two-frame Explain sleeve and rear-hair retouch."""
import argparse
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
import uuid
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
V163 = DEV/"nagi-fullbody-new-art-v3-tracking-v163"
V162 = DEV/"nagi-fullbody-new-art-v3-tracking-v162"
sys.path.insert(0,str(V163/"source"))
from verify_v163 import BG, FULL, UPPER, compose, draw, previous, step_errors


OLD = V163.name
NEW = OLD.removesuffix("163")+"164"
PANEL = (1440,806)
CONTACT = (184,332,277,430)
FRAMES = (22,23,24,25)


def package(base,work,output):
    runtime = output/"runtime"
    copytree(base,runtime,dirs_exist_ok=True,ignore=lambda path,names:[n for n in names if n.startswith(OLD)])
    model = previous.read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    previous.write(runtime/f"{NEW}.model3.json",model)
    vts = previous.read(base/f"{OLD}.vtube.json")
    vts["Name"] = vts["Name"].removesuffix("163")+"164"
    vts["ModelID"] = uuid.uuid5(uuid.NAMESPACE_DNS,NEW).hex
    vts["FileReferences"]["Model"] = f"{NEW}.model3.json"
    previous.write(runtime/f"{NEW}.vtube.json",vts)
    for name in [f"{NEW}.moc3",*model["FileReferences"]["Textures"]]:
        copy2(work/name,runtime/name)
    with ZipFile(output/f"{NEW}-VTS.zip","w",ZIP_DEFLATED,compresslevel=4) as archive:
        for path in sorted(runtime.rglob("*")):
            if path.is_file():
                archive.write(path,Path(NEW)/path.relative_to(runtime))
    return runtime


def sheets(before,after,art,preview):
    canvas = Image.new("RGB",(1480,685),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(18,9),"瀬尾凪「説明」 0.767秒の袖・後ろ髪と原画",28)
    draw(pen,(18,46),"青緑 原画 / 朱 モデル  |  同じ座標と倍率",18)
    a,b = Image.fromarray(before[23]),Image.fromarray(after[23])
    panels = (("0.767秒の全身原画",art),("v163",a),("v164",b),
              ("原画とv163",previous.outline(art,a)),("原画とv164",previous.outline(art,b)))
    for j,(label,image) in enumerate(panels):
        x=15+293*j
        draw(pen,(x,79),label,17)
        previous.fitted(canvas,image,(x,104,277,315),UPPER)
        previous.fitted(canvas,image,(x,424,277,208),CONTACT)
    draw(pen,(18,653),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(preview/"explain-0767-hair-sleeve-overlay.jpg",quality=96,subsampling=0)

    canvas = Image.new("RGB",(1376,690),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(18,8),"瀬尾凪「説明」  ひじ下の袖・毛先の切り替わり",27)
    for i,(seq,label) in enumerate(((before,"v163"),(after,"v164"))):
        y = 51+306*i
        for j,f in enumerate(FRAMES):
            x = 15+341*j
            draw(pen,(x,y),f"{label}  {f/30:.3f}秒",17)
            previous.fitted(canvas,Image.fromarray(seq[f]),(x,y+26,326,269),(152,303,276,434))
    draw(pen,(18,660),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(preview/"explain-hair-sleeve-transition.jpg",quality=96,subsampling=0)


def comparison_frame(before,after,f):
    canvas = Image.new("RGB",PANEL,BG)
    pen = ImageDraw.Draw(canvas)
    t = (f-previous.EXPLAIN_START)/30
    draw(pen,(20,10),f"瀬尾凪「説明」  {t:.3f}秒" if t>=0 else "瀬尾凪「説明」  動作前の待機",29)
    draw(pen,(20,48),"左 v163 / 右 v164  |  全身・右腕の拡大",19)
    for i,data in enumerate((before,after)):
        x = 16+i*715
        image = Image.fromarray(data[f])
        previous.fitted(canvas,image,(x,89,382,672),FULL)
        previous.fitted(canvas,image,(x+375,166,315,500),UPPER)
    draw(pen,(20,778),"瀬尾凪 / こまいろ日和 / CC BY 4.0  |  VOICEVOX:波音リツ",17)
    return canvas


def video(path,voice,before,after):
    start,end = previous.VIDEO_START,previous.VIDEO_END
    ffmpeg = [
        "ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{PANEL[0]}x{PANEL[1]}",
        "-r","30","-i","-","-ss",str(start/30),"-i",str(voice),"-map","0:v","-map","1:a",
        "-t",str((end-start)/30),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","160k","-movflags","+faststart",str(path),
    ]
    with subprocess.Popen(ffmpeg,stdin=subprocess.PIPE) as encoder:
        for f in range(start,end):
            encoder.stdin.write(comparison_frame(before,after,f).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:v","-map","0:a","-f","null","-"],check=True)


def contact_steps(seq):
    l,t,r,b = CONTACT
    contact = np.asarray(seq[:,t:b,l:r],dtype=np.int16)
    return np.abs(np.diff(contact,axis=0)).mean(axis=(1,2,3))


def main(args):
    runtime = package(args.base,args.work,args.output)
    assert all((runtime/"motions"/m.name).read_bytes()==m.read_bytes() for m in (args.base/"motions").glob("*.json"))
    raw = previous.render_explain(runtime,args.work/"explain-audit",args.work,args.cubism)
    old = previous.load_frames(args.standalone)
    changes = previous.bounds(old,raw)
    assert set(changes)=={22,23},changes
    assert all(177<=l<=r<=278 and 319<=t<=b<=432 for l,t,r,b in changes.values()),changes
    assert np.array_equal(old[24:26],raw[24:26])
    assert np.array_equal(raw[:,800:],old[:,800:])
    assert np.array_equal(raw[0],raw[-1])
    for f in changes:
        red,green,blue = np.moveaxis(old[f].astype(np.int16),-1,0)
        skin = (red>120)&(red-green>13)&(green-blue>1)
        assert np.array_equal(old[f][skin],raw[f][skin])
        assert np.array_equal(old[f,302:360,:207],raw[f,302:360,:207])

    contact = list(map(contact_steps,(old,raw)))
    arm = list(map(step_errors,(old,raw)))
    print("contact", [np.round(s[21:25],2).tolist() for s in contact],
          "arm", [np.round(s[21:25],2).tolist() for s in arm],flush=True)
    assert contact[1][23]<contact[0][23]
    assert max(contact[1][21:24])<max(contact[0][21:24])
    assert arm[1][24]==arm[0][24]

    with Image.open(V162/"preview/registered-art/explain-023.png") as image:
        art = compose(image.convert("RGBA"))
    preview = args.output/"preview"
    sheets(old,raw,art,preview)
    metrics = [previous.stat(art,Image.fromarray(seq[23]),CONTACT) for seq in (old,raw)]

    timings = previous.schedule(runtime)
    (args.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario = previous.previous.preview_runtime.render(runtime,timings,args.work/"compare",
                                args.work,args.cubism,"continuity-v164")
    old_scenario = previous.load_frames(args.continuity)
    scenario_changes = previous.bounds(old_scenario,scenario)
    assert set(scenario_changes) == {previous.EXPLAIN_START+f for f in changes},scenario_changes
    assert np.array_equal(old_scenario[:,800:],scenario[:,800:])
    video(preview/"v163-v164-explain-wave-ritsu.mp4",args.voice,old_scenario,scenario)
    previous.write(preview/"verification.json",{
        "fps":30,"standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":changes,"scenario_changed_bounds":scenario_changes,
        "art_contact_roi":CONTACT,"art_contact_before_after":metrics,
        "transition_rgb_mae":{"first_pair":[21,22],"contact_before":np.round(contact[0][21:25],3).tolist(),
                               "contact_after":np.round(contact[1][21:25],3).tolist(),
                               "arm_before":np.round(arm[0][21:25],3).tolist(),
                               "arm_after":np.round(arm[1][21:25],3).tolist()},
        "frames_24_25_identical":True,"skin_and_wrist_contact_identical":True,"feet_pixels_identical":True,
        "idle_end_equals_start":True,"motion_files_identical":True,
        "audio_excerpt_start_s":previous.VIDEO_START/30,"gesture_start_s":previous.EXPLAIN_START/30,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
