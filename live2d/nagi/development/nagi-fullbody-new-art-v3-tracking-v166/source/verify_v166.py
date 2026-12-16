"""Verify the screen-right shoulder in the Explain entry and return."""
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
V165 = DEV/"nagi-fullbody-new-art-v3-tracking-v165"
sys.path.insert(0,str(V163/"source"))
from verify_v163 import BG, FULL, UPPER, compose, draw, previous


OLD = V165.name
NEW = OLD.removesuffix("165")+"166"
PANEL = (1440,806)
CONTACT = (184,332,277,430)
ROI = (365,204,470,315)


def package(base,work,output):
    runtime = output/"runtime"
    copytree(base,runtime,dirs_exist_ok=True,ignore=lambda path,names:[n for n in names if n.startswith(OLD)])
    model = previous.read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    previous.write(runtime/f"{NEW}.model3.json",model)
    vts = previous.read(base/f"{OLD}.vtube.json")
    vts["Name"] = vts["Name"].removesuffix("165")+"166"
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


def shoulder_sheet(old,new,idle,preview):
    frames = (0,5,7,71,73,75,76)
    crop = (341,184,461,333)
    canvas = Image.new("RGB",(1420,860),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(17,9),"瀬尾凪「説明」 画面右の肩・後ろ髪と待機原画",27)
    draw(pen,(17,48),"青緑 待機原画 ／ 朱 モデル  |  比較範囲と倍率は共通",17)
    titles = ("v165","v166","重ね合わせ")
    for col,frame in enumerate(frames):
        x = 14+col*200
        a,b = Image.fromarray(old[frame]),Image.fromarray(new[frame])
        images = (a,b,previous.outline(idle,b))
        for row,(title,img) in enumerate(zip(titles,images,strict=True)):
            y = 80+row*246
            draw(pen,(x,y),f"{frame/30:.3f}秒 {title}",14)
            previous.fitted(canvas,img,(x,y+24,190,218),crop)
    draw(pen,(18,826),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(preview/"explain-shoulder-idle-overlay.jpg",quality=96,subsampling=0)


def comparison_frame(before,after,f):
    canvas = Image.new("RGB",PANEL,BG)
    pen = ImageDraw.Draw(canvas)
    t = (f-previous.EXPLAIN_START)/30
    draw(pen,(20,10),f"瀬尾凪「説明」  {t:.3f}秒" if t>=0 else "瀬尾凪「説明」  動作前の待機",29)
    draw(pen,(20,48),"左 v165 / 右 v166  |  全身・画面右の肩と後ろ髪",19)
    for i,data in enumerate((before,after)):
        x = 16+i*715
        image = Image.fromarray(data[f])
        previous.fitted(canvas,image,(x,89,382,672),FULL)
        previous.fitted(canvas,image,(x+375,166,315,500),(341,184,461,333))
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


def remaining_art_sheet(raw,references,preview):
    canvas = Image.new("RGB",(1116,725),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(18,9),"瀬尾凪「説明」  差し出し後半・腕の戻りと原画",27)
    draw(pen,(18,47),"青緑 原画 ／ 朱 モデル  |  画面右の肩と後ろ髪",17)
    for row,(frame,source,art) in enumerate(references):
        y = 79+row*306
        model = Image.fromarray(raw[frame])
        panels = ((f"{frame/30:.3f}秒 {source}",art),("v165・v166",model),("輪郭の重ね合わせ",previous.outline(art,model)))
        for col,(label,img) in enumerate(panels):
            x = 18+col*364
            draw(pen,(x,y),label,17)
            previous.fitted(canvas,img,(x,y+29,347,263),(351,187,466,444))
    draw(pen,(18,688),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(preview/"explain-mid-return-art-audit.jpg",quality=95,subsampling=0)


def shoulder_statistics(raw):
    l,t,r,b = ROI
    seq = np.asarray(raw[:,t:b,l:r],dtype=np.int16)
    steps = np.abs(np.diff(seq,axis=0)).mean(axis=(1,2,3))
    edge_y = range(219,291)
    row = np.asarray(raw[:,edge_y,l:r],dtype=np.int16)
    bg = np.asarray(raw[:,edge_y,600:601],dtype=np.int16)
    contour = np.abs(row-bg).max(axis=3)>24
    assert np.all(contour.any(axis=-1))
    x = r-1-np.argmax(contour[...,::-1],axis=2)
    edge_steps = np.abs(np.diff(x,axis=0)).max(axis=1)
    limits = ((4,5,10),(70,76,76))
    return {
        name:{"rgb_mae":round(float(steps[frame-1]),3),
              "edge_step_px":int(edge_steps[frame-1]),
              "largest_local_rgb_step":round(float(steps[start:end].max()),3),
              "largest_local_edge_step_px":int(edge_steps[start:end].max())}
        for name,(start,frame,end) in zip(("entry","return"),limits,strict=True)
    }


def main(args):
    runtime = package(args.base,args.work,args.output)
    assert all((runtime/"motions"/m.name).read_bytes()==m.read_bytes() for m in (args.base/"motions").glob("*.json"))
    raw = previous.render_explain(runtime,args.work/"explain-audit",args.work,args.cubism)
    old = previous.load_frames(args.standalone)
    frames = set(range(5,10)) | set(range(71,76))
    changes = previous.bounds(old,raw)
    assert set(changes)==frames,changes
    assert all(350<=l<=r<=460 and 191<=t<=b<=322 for l,t,r,b in changes.values()),changes
    assert np.array_equal(raw[0],raw[-1])
    assert np.array_equal(old[:,:,:349],raw[:,:,:349])
    assert np.array_equal(old[22:26],raw[22:26])
    assert np.array_equal(old[:,800:],raw[:,800:])
    step_before,step_after = map(shoulder_statistics,(old,raw))
    print("shoulder",step_before,step_after,flush=True)
    for key in ("entry","return"):
        assert step_after[key]["rgb_mae"] < step_before[key]["rgb_mae"]
        assert step_after[key]["largest_local_rgb_step"] < step_before[key]["largest_local_rgb_step"]
        assert step_after[key]["largest_local_edge_step_px"] < step_before[key]["largest_local_edge_step_px"]

    preview = args.output/"preview"
    sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v150/source"))
    from audit_explain_v150 import body_image
    idle,explain4 = (body_image(k)[0] for k in ("idle","explain-04"))
    with Image.open(args.art120) as image:
        timed_art = image.convert("RGB")
    audit = {str(f):previous.stat(ref,Image.fromarray(old[f]),(365,205,469,454))
             for f,ref in ((36,timed_art),(63,explain4))}
    remaining_art_sheet(old,((36,"時刻指定原画",timed_art),(63,"原画「説明04」",explain4)),preview)
    shoulder_sheet(old,raw,idle,preview)
    timings = previous.schedule(runtime)
    (args.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario = previous.previous.preview_runtime.render(runtime,timings,args.work/"compare",
                                args.work,args.cubism,"continuity-v166")
    old_scenario = previous.load_frames(args.continuity)
    scenario_changes = previous.bounds(old_scenario,scenario)
    assert set(scenario_changes) <= {previous.EXPLAIN_START+f for f in frames},scenario_changes
    assert np.array_equal(old_scenario[:,800:],scenario[:,800:])
    assert np.array_equal(old_scenario[:,:,:347],scenario[:,:,:347])
    video(preview/"v165-v166-explain-wave-ritsu.mp4",args.voice,old_scenario,scenario)
    previous.write(preview/"verification.json",{
        "fps":30,"standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":changes,"scenario_changed_bounds":scenario_changes,
        "shoulder_region":ROI,"shoulder_steps":{"before":step_before,"after":step_after},
        "right_shoulder_art_checks":{"36":"timed art at 1.200 s","63":"approved Explain 04","region":[365,205,469,454],"measurements":audit},
        "reaching_arm_identical":True,"frames_22_25_identical":True,
        "feet_pixels_identical":True,"idle_end_equals_start":True,"motion_files_identical":True,
        "audio_excerpt_start_s":previous.VIDEO_START/30,"gesture_start_s":previous.EXPLAIN_START/30,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output","standalone","continuity","voice","cubism","art120"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
