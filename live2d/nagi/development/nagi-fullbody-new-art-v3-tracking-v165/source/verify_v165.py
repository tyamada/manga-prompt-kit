"""Verify the Explain cuff fringe against the registered source drawing."""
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
V164 = DEV/"nagi-fullbody-new-art-v3-tracking-v164"
V162 = DEV/"nagi-fullbody-new-art-v3-tracking-v162"
sys.path.insert(0,str(V163/"source"))
from verify_v163 import BG, FULL, UPPER, compose, draw, previous


OLD = V164.name
NEW = OLD.removesuffix("164")+"165"
PANEL = (1440,806)
CONTACT = (184,332,277,430)
TRACE = (187,377,202,387)


def package(base,work,output):
    runtime = output/"runtime"
    copytree(base,runtime,dirs_exist_ok=True,ignore=lambda path,names:[n for n in names if n.startswith(OLD)])
    model = previous.read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    previous.write(runtime/f"{NEW}.model3.json",model)
    vts = previous.read(base/f"{OLD}.vtube.json")
    vts["Name"] = vts["Name"].removesuffix("164")+"165"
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
    canvas = Image.new("RGB",(1476,656),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(18,9),"瀬尾凪「説明」0.767秒  袖口の下と原画の照合",27)
    draw(pen,(18,45),"青緑 原画 / 朱 モデル  |  下段は袖口と毛先の拡大",17)
    first,last = Image.fromarray(before[23]),Image.fromarray(after[23])
    pairs = (("原画",art),("v164",first),("v165",last),
             ("原画とv164",previous.outline(art,first)),("原画とv165",previous.outline(art,last)))
    for j,(label,image) in enumerate(pairs):
        x = 16+292*j
        draw(pen,(x,78),label,18)
        previous.fitted(canvas,image,(x,108,275,302),UPPER)
        previous.fitted(canvas,image,(x,423,275,193),(166,341,228,399))
    draw(pen,(18,629),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    canvas.save(preview/"explain-0767-cuff-fringe-overlay.jpg",quality=96,subsampling=0)

    frames = (22,23,24,25)
    canvas = Image.new("RGB",(1300,551),BG)
    pen = ImageDraw.Draw(canvas)
    draw(pen,(17,10),"瀬尾凪「説明」 袖口と小指の連続コマ",27)
    for i,(seq,label) in enumerate(((before,"v164"),(after,"v165"))):
        for j,f in enumerate(frames):
            x,y = 14+j*321,55+i*238
            draw(pen,(x,y),f"{label}  {f/30:.3f}秒",17)
            previous.fitted(canvas,Image.fromarray(seq[f]),(x,y+26,308,193),(143,302,258,421))
    canvas.save(preview/"explain-cuff-fringe-transition.jpg",quality=96,subsampling=0)


def comparison_frame(before,after,f):
    canvas = Image.new("RGB",PANEL,BG)
    pen = ImageDraw.Draw(canvas)
    t = (f-previous.EXPLAIN_START)/30
    draw(pen,(20,10),f"瀬尾凪「説明」  {t:.3f}秒" if t>=0 else "瀬尾凪「説明」  動作前の待機",29)
    draw(pen,(20,48),"左 v164 / 右 v165  |  全身・右腕の拡大",19)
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


def contrast(seq,background):
    l,t,r,b = TRACE
    pixels = np.asarray(seq[23,t:b,l:r],dtype=np.int16)
    values = np.max(np.abs(pixels-background),axis=2)
    return {"mean":round(float(values.mean()),3),"peak":int(values.max()),"pixels_over_5":int((values>5).sum())}


def main(args):
    runtime = package(args.base,args.work,args.output)
    assert all((runtime/"motions"/m.name).read_bytes()==m.read_bytes() for m in (args.base/"motions").glob("*.json"))
    raw = previous.render_explain(runtime,args.work/"explain-audit",args.work,args.cubism)
    old = previous.load_frames(args.standalone)
    changes = previous.bounds(old,raw)
    assert set(changes)=={23},changes
    l,t,r,b = changes[23]
    assert 181<=l<=r<=218 and 373<=t<=b<=390,changes
    assert np.array_equal(raw[0],raw[-1])
    assert np.array_equal(old[24:26],raw[24:26])
    assert np.array_equal(old[:,800:],raw[:,800:])
    assert np.array_equal(old[23,:374],raw[23,:374])
    hair_rounding = np.abs(old[23,:,206:].astype(np.int16)-raw[23,:,206:]).max()
    assert hair_rounding <= 2
    bg = old[23,386,170].astype(np.int16)
    assert np.array_equal(bg,raw[23,386,170])
    measured = [contrast(seq,bg) for seq in (old,raw)]
    print("standalone",changes,"contrast",measured,flush=True)
    assert measured[1]["peak"]<measured[0]["peak"] and measured[1]["pixels_over_5"]<measured[0]["pixels_over_5"]

    preview = args.output/"preview"
    with Image.open(V162/"preview/registered-art/explain-023.png") as image:
        art = compose(image.convert("RGBA"))
    sheets(old,raw,art,preview)
    art_metrics = [previous.stat(art,Image.fromarray(seq[23]),CONTACT) for seq in (old,raw)]
    timings = previous.schedule(runtime)
    (args.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario = previous.previous.preview_runtime.render(runtime,timings,args.work/"compare",
                                args.work,args.cubism,"continuity-v165")
    old_scenario = previous.load_frames(args.continuity)
    scenario_changes = previous.bounds(old_scenario,scenario)
    assert set(scenario_changes)=={previous.EXPLAIN_START+23},scenario_changes
    assert np.array_equal(scenario[previous.EXPLAIN_START+24:previous.EXPLAIN_START+26],
                          old_scenario[previous.EXPLAIN_START+24:previous.EXPLAIN_START+26])
    assert np.array_equal(old_scenario[:,800:],scenario[:,800:])
    video(preview/"v164-v165-explain-wave-ritsu.mp4",args.voice,old_scenario,scenario)
    previous.write(preview/"verification.json",{
        "fps":30,"standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":changes,"scenario_changed_bounds":scenario_changes,
        "trace_roi":TRACE,"trace_before_after":measured,"art_contact_before_after":art_metrics,
        "frames_24_25_identical":True,"arm_above_trace_identical":True,
        "rear_hair_max_render_delta":int(hair_rounding),
        "feet_pixels_identical":True,"idle_end_equals_start":True,"motion_files_identical":True,
        "audio_excerpt_start_s":previous.VIDEO_START/30,"gesture_start_s":previous.EXPLAIN_START/30,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
