"""Package v160 and verify that only the Explain 02 edge coverage at the lower end of the little finger."""
import argparse
import json
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
import uuid
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from PIL import Image,ImageDraw

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v150/source"))
from audit_explain_v150 import render as render_explain, previous, font, BG, INK, fitted, body_image, outline, stat
from verify_v150 import schedule
from prepare_v160 import REFERENCE

OLD="nagi-fullbody-new-art-v3-tracking-v159"
NEW="nagi-fullbody-new-art-v3-tracking-v160"
PANEL=(1240,730)
FULL=(55,26,578,937)
DETAIL=(133,182,376,451)
FRAMES={24,25,26}
EXPLAIN_START=105
VIDEO_START, VIDEO_END=99,198


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def package(base, work, output):
    runtime=output/"runtime"
    copytree(base,runtime,dirs_exist_ok=True,ignore=lambda _, names:[n for n in names if n.startswith(OLD)])
    model=read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"]=f"{NEW}.moc3"
    write(runtime/f"{NEW}.model3.json",model)
    vts=read(base/f"{OLD}.vtube.json")
    vts["Name"]=vts["Name"].removesuffix("159")+"160"
    vts["ModelID"]=uuid.uuid5(uuid.NAMESPACE_DNS,NEW).hex
    vts["FileReferences"]["Model"]=f"{NEW}.model3.json"
    write(runtime/f"{NEW}.vtube.json",vts)
    for name in [f"{NEW}.moc3",*model["FileReferences"]["Textures"]]:
        copy2(work/name,runtime/name)
    with ZipFile(output/f"{NEW}-VTS.zip","w",ZIP_DEFLATED,compresslevel=4) as zipped:
        for p in sorted(runtime.rglob("*")):
            if p.is_file():
                zipped.write(p,Path(NEW)/p.relative_to(runtime))
    return runtime


def reference_sheet(a,b,art,out):
    before,after=(Image.fromarray(seq[25]) for seq in (a,b))
    overlays=[outline(art,version) for version in (before,after)]
    canvas=Image.new("RGB",(1240,752),BG)
    pen=ImageDraw.Draw(canvas)
    pen.text((16,10),"瀬尾凪「説明」0.833秒  新規原画との照合",font=font(26),fill=INK)
    pen.text((17,45),"重ね合わせ：青緑 原画 ／ 朱 モデル",font=font(16),fill=INK)
    for i,(label,image) in enumerate(zip(("原画","v159","v160","原画とv159","原画とv160"),
                                         (art,before,after,*overlays),strict=True)):
        x=14+i*246
        pen.text((x,76),label,font=font(18),fill=INK)
        fitted(canvas,image,(x,105,234,363),FULL)
        fitted(canvas,image,(x,492,234,216),(179,347,224,388))
    pen.text((16,723),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(15),fill=INK)
    canvas.save(out,quality=95,subsampling=0)


def board(a,b,frame):
    canvas=Image.new("RGB",PANEL,BG)
    pen=ImageDraw.Draw(canvas)
    t=(frame-EXPLAIN_START)/30
    label=f"{t:.3f}秒" if t>=0 else "動作前の待機"
    pen.text((17,9),f"瀬尾凪「説明」  {label}",font=font(27),fill=INK)
    pen.text((17,43),"同じ画角・同じナレーション  |  全身と袖の拡大",font=font(16),fill=INK)
    for i,(data,caption) in enumerate(((a,"v159 修正前"),(b,"v160 修正後"))):
        x=17+618*i
        pen.text((x,74),caption,font=font(21),fill=INK)
        image=Image.fromarray(data[frame])
        fitted(canvas,image,(x,105,324,590),FULL)
        fitted(canvas,image,(x+326,160,261,435),DETAIL)
    pen.text((18,704),"瀬尾凪 / こまいろ日和 / CC BY 4.0  |  VOICEVOX:波音リツ",font=font(15),fill=INK)
    return canvas


def video(path, voice, a, b):
    args=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{PANEL[0]}x{PANEL[1]}",
          "-r","30","-i","-","-ss",str(VIDEO_START/30),"-i",str(voice),"-map","0:v","-map","1:a",
          "-t",str((VIDEO_END-VIDEO_START)/30),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
          "-c:a","aac","-b:a","160k","-movflags","+faststart",str(path)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as p:
        for f in range(VIDEO_START,VIDEO_END):
            p.stdin.write(board(a,b,f).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("Comparison video encoding failed")


def load_frames(path):
    return np.memmap(path,dtype=np.uint8,mode="r").reshape(-1,960,640,3)


def bounds(a,b):
    result={}
    for i,(before,after) in enumerate(zip(a,b,strict=True)):
        ys,xs=np.where(np.max(np.abs(before.astype(np.int16)-after),axis=2)>1)
        if len(xs):
            result[i]=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    return result


def main(p):
    runtime=package(p.base,p.work,p.out)
    assert all((runtime/"motions"/f.name).read_bytes()==f.read_bytes() for f in (p.base/"motions").glob("*.json"))
    raw=render_explain(runtime,p.work/"explain-audit",p.work,p.cubism)
    original=load_frames(p.standalone)
    diff=bounds(original,raw)
    assert set(diff)<=FRAMES and 25 in diff,diff
    assert all(187<=l<=r<=202 and 358<=t<=b<=371 for l,t,r,b in diff.values()),diff
    assert np.array_equal(raw[0],raw[-1])
    regions={"fingertips":(157,299,204,358),"cuff":(211,313,249,358),"rear_hair_tips":(221,392,270,436)}
    with Image.open(REFERENCE) as image:
        registered=image.convert("RGBA")
    filled=Image.new("RGBA",registered.size,(244,245,248,255))
    filled.alpha_composite(registered)
    art=filled.convert("RGB")
    measures={key:[stat(art,Image.fromarray(seq[25]),region) for seq in (original,raw)]
              for key,region in regions.items()}
    assert np.array_equal(original[:,290:358,146:280],raw[:,290:358,146:280])
    assert np.array_equal(original[:,376:440,210:278],raw[:,376:440,210:278])
    assert measures["rear_hair_tips"][1]==measures["rear_hair_tips"][0],measures
    area=np.s_[363:373,191:209]
    blank=np.asarray(registered)[area][...,3]<12
    trace=[]
    for seq in (original,raw):
        roi=seq[25][area].astype(np.int16)
        background=seq[25,371,142].astype(np.int16)
        contrast=np.abs(roi-background).max(axis=2)
        trace.append({"mean":round(float(contrast[blank].mean()),3),
                      "peak":int(contrast[blank].max()),
                      "pixels_over_5":int((contrast[blank]>5).sum())})
    assert trace[1]["mean"]<trace[0]["mean"],trace
    assert trace[1]["pixels_over_5"]<trace[0]["pixels_over_5"],trace
    peaks=[round(float(np.abs(np.diff(seq[22:30,358:440,175:273].astype(np.int16),axis=0)).mean(axis=(1,2,3)).max()),3)
           for seq in (original,raw)]
    assert np.array_equal(original[:,800:],raw[:,800:])
    rows=schedule(runtime)
    (p.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario=previous.preview_runtime.render(runtime,rows,p.work/"compare",p.work,p.cubism,"continuity-v160")
    previous_scenario=load_frames(p.continuity)
    scenario_diff=bounds(previous_scenario,scenario)
    assert set(scenario_diff)=={EXPLAIN_START+f for f in diff},scenario_diff
    assert all(185<=l<=r<=204 and 356<=t<=b<=373 for l,t,r,b in scenario_diff.values()),scenario_diff
    preview=p.out/"preview"
    reference_sheet(original,raw,art,preview/"explain-0833-v159-v160-overlay.jpg")
    video(preview/"v159-v160-explain-wave-ritsu.mp4",p.voice,previous_scenario,scenario)
    write(preview/"verification.json",{
        "standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":diff,"scenario_changed_bounds":scenario_diff,
        "new_art_frame_25_metrics":measures,"hand_trace_contrast":trace,"adjacent_rgb_mae_peak":peaks,"motion_files_identical":True,"feet_pixels_identical":True,"bounds_rgb_threshold":1,
        "audio_excerpt_start_s":VIDEO_START/30,"gesture_start_s":EXPLAIN_START/30,
    })
    print(measures,trace,peaks,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
