"""Verify the two Explain reference poses and the bridge into F025."""
import argparse
import hashlib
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
V162 = DEV/"nagi-fullbody-new-art-v3-tracking-v162"
sys.path.insert(0,str(V162/"source"))
from verify_v162 import BG, INK, FULL, UPPER, compose, draw, previous, step_errors


OLD = V162.name
NEW = OLD.removesuffix("162")+"163"
KEYS = (23,25,32)
PANEL = (1440,806)
HAND = (117,292,227,382)
FINGER = (173,350,207,372)
DETAIL = (137,290,268,402)


def package(base,work,output):
    runtime = output/"runtime"
    copytree(base,runtime,dirs_exist_ok=True,ignore=lambda path,names:[n for n in names if n.startswith(OLD)])
    model = previous.read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    previous.write(runtime/f"{NEW}.model3.json",model)
    vts = previous.read(base/f"{OLD}.vtube.json")
    vts["Name"] = vts["Name"].removesuffix("162")+"163"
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


def hand_center(image):
    l,t,r,b = HAND
    red,green,blue = np.moveaxis(np.asarray(image)[t:b,l:r,:3].astype(np.int16),-1,0)
    skin = (red>170)&(blue<234)&(red-green>13)&(green-blue>2)
    # Ignore isolated skin-colored antialiasing samples.
    n,labels,stats,_ = cv2.connectedComponentsWithStats(skin.astype(np.uint8),8)
    if n < 2:
        raise ValueError("Hand color region not found")
    y,x = np.where(labels == 1+np.argmax(stats[1:,cv2.CC_STAT_AREA]))
    at_wrist = x >= np.percentile(x,95)
    return np.array([x.mean()+l,y.mean()+t]),np.array([np.median(x[at_wrist])+l,np.median(y[at_wrist])+t])


def reference_sheet(before,after,refs,path):
    canvas = Image.new("RGB",(1476,65+270*len(refs)+33),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(18,9),"瀬尾凪「説明」 原画とv162・v163の重ね合わせ",28)
    draw(pen,(18,43),"青緑 原画 / 朱 モデル  |  同じ座標と倍率",18)
    for i,(f,art) in enumerate(refs.items()):
        y = 73+i*270
        a,b = Image.fromarray(before[f]),Image.fromarray(after[f])
        for j,(label,im) in enumerate(((f"{f/30:.3f}秒 原画",art),("v162",a),("v163",b),
                 ("原画とv162",previous.outline(art,a)),("原画とv163",previous.outline(art,b)))):
            x = 16+j*291
            draw(pen,(x,y),label,17)
            previous.fitted(canvas,im,(x,y+26,281,231),UPPER)
        pen.line((15,y+260,1460,y+260),fill="#c4cdd8")
    draw(pen,(18,canvas.height-25),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(path,quality=96,subsampling=0)


def bridge_sheet(before,after,path):
    canvas = Image.new("RGB",(1360,542),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(16,10),"瀬尾凪「説明」  0.767〜0.867秒の手と袖口",26)
    for i,frames in enumerate((before,after)):
        y = 65+i*233
        for j,f in enumerate((23,24,25,26)):
            x=15+j*334
            draw(pen,(x,y),f"v{162+i}   {f/30:.3f}秒",16)
            previous.fitted(canvas,Image.fromarray(frames[f]),(x,y+25,324,190),DETAIL)
    canvas.save(path,quality=95,subsampling=0)


def board(before,after,f):
    canvas = Image.new("RGB",PANEL,BG)
    pen = ImageDraw.Draw(canvas)
    t = (f-previous.EXPLAIN_START)/30
    draw(pen,(20,10),f"瀬尾凪「説明」  {t:.3f}秒" if t>=0 else "瀬尾凪「説明」  動作前の待機",29)
    draw(pen,(20,48),"左 v162  /  右 v163  |  全身・右腕の拡大",19)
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
            encoder.stdin.write(board(before,after,f).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:v","-map","0:a","-f","null","-"],check=True)


def compare(before,after,refs):
    result = {}
    for f,art in refs.items():
        center,wrist = hand_center(art)
        errors = []
        for seq in (before,after):
            image = Image.fromarray(seq[f])
            hand,join = hand_center(image)
            errors.append({"hand_center_error_px":round(float(np.linalg.norm(hand-center)),2),
                           "wrist_estimate_error_px":round(float(np.linalg.norm(join-wrist)),2),
                           "hand_center_xy":np.round(hand,2).tolist(),
                           "wrist_estimate_xy":np.round(join,2).tolist(),
                           "art_comparison":previous.stat(art,image,UPPER)})
        result[f] = {"reference_hand_center_xy":np.round(center,2).tolist(),
                     "reference_wrist_estimate_xy":np.round(wrist,2).tolist(),"before_after":errors}
    return result


def main(args):
    runtime = package(args.base,args.work,args.output)
    assert all((runtime/"motions"/m.name).read_bytes()==m.read_bytes() for m in (args.base/"motions").glob("*.json"))
    raw = previous.render_explain(runtime,args.work/"explain-audit",args.work,args.cubism)
    old = previous.load_frames(args.standalone)
    changes = previous.bounds(old,raw)
    assert set(changes) <= set(range(19,36)),changes
    assert {23,24,32} <= set(changes),changes
    assert all(100<=l<=r<=292 and 264<=t<=b<=457 for l,t,r,b in changes.values()),changes
    assert np.array_equal(raw[0],raw[-1])
    assert np.array_equal(raw[:,800:],old[:,800:])
    l,t,r,b=FINGER
    assert np.array_equal(old[25,t:b,l:r],raw[25,t:b,l:r])
    assert np.array_equal(old[25],raw[25])

    refs = {}
    for f in KEYS:
        with Image.open(V162/"preview/registered-art"/f"explain-{f:03}.png") as im:
            refs[f] = compose(im.convert("RGBA"))
    metrics = compare(old,raw,refs)
    for frame in (23,32):
        a,b = metrics[frame]["before_after"]
        assert b["hand_center_error_px"]<a["hand_center_error_px"],metrics
        assert b["wrist_estimate_error_px"]<a["wrist_estimate_error_px"],metrics
    steps = [step_errors(seq) for seq in (old,raw)]
    bridge = [float(value[24]) for value in steps]
    print(metrics, [np.round(s[21:27],3).tolist() for s in steps],flush=True)
    assert bridge[1]<bridge[0],bridge
    preview = args.output/"preview"
    reference_sheet(old,raw,refs,preview/"explain-poses-overlay.jpg")
    bridge_sheet(old,raw,preview/"explain-bridge-0800-0833.jpg")

    timings = previous.schedule(runtime)
    (args.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario = previous.previous.preview_runtime.render(runtime,timings,args.work/"compare",
                                args.work,args.cubism,"continuity-v163")
    old_scenario = previous.load_frames(args.continuity)
    scenario_changes = previous.bounds(old_scenario,scenario)
    assert set(scenario_changes) == {previous.EXPLAIN_START+f for f in changes},scenario_changes
    assert np.array_equal(old_scenario[:,800:],scenario[:,800:])
    movie = preview/"v162-v163-explain-wave-ritsu.mp4"
    video(movie,args.voice,old_scenario,scenario)
    with movie.open("rb") as stream:
        checksum = hashlib.file_digest(stream,"sha256").hexdigest()
    previous.write(preview/"verification.json",{
        "fps":30,"standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":changes,"scenario_changed_bounds":scenario_changes,
        "art_position_metrics":metrics,
        "transition_rgb_mae":{"first_pair":[21,22],"before":np.round(steps[0][21:27],3).tolist(),
                               "after":np.round(steps[1][21:27],3).tolist()},
        "frame_25_identical":True,"finger_roi":FINGER,"feet_pixels_identical":True,
        "idle_end_equals_start":True,"motion_files_identical":True,
        "audio_excerpt_start_s":previous.VIDEO_START/30,"gesture_start_s":previous.EXPLAIN_START/30,
        "video_sha256":checksum,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
