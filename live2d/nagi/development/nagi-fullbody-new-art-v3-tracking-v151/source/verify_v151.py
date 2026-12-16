"""Package v151 and verify that only the Explain entry and exit artwork changes."""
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
from audit_explain_v150 import render as render_explain, previous, font, BG, INK, fitted
from verify_v150 import schedule

OLD="nagi-fullbody-new-art-v3-tracking-v150"
NEW="nagi-fullbody-new-art-v3-tracking-v151"
ROI=(174,194,282,421)
PANEL=(1240,730)
FULL=(55,26,578,937)
DETAIL=(133,182,376,451)
FRAMES={5,6,7,73,74,75}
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
    vts["Name"]=vts["Name"].removesuffix("150")+"151"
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


def transition_sheet(a,b,out):
    frames=[4,5,6,7,8,73,74,75,76,77]
    canvas=Image.new("RGB",(1270,856),BG)
    pen=ImageDraw.Draw(canvas)
    pen.text((16,10),"瀬尾凪「説明」  袖と後ろ髪の切り替え",font=font(27),fill=INK)
    pen.text((17,44),"各時刻の上段 v150・下段 v151  |  Cubism Core",font=font(17),fill=INK)
    for i,f in enumerate(frames):
        x,y=15+i%5*250,76+i//5*372
        pen.text((x,y),f"{f/30:.3f}秒  F{f:03}",font=font(18),fill=INK)
        for j,data in enumerate((a,b)):
            fitted(canvas,Image.fromarray(data[f]),(x,y+25+j*169,240,163),DETAIL)
    pen.text((16,827),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(15),fill=INK)
    canvas.save(out,quality=95,subsampling=0)


def board(a,b,frame):
    canvas=Image.new("RGB",PANEL,BG)
    pen=ImageDraw.Draw(canvas)
    t=(frame-EXPLAIN_START)/30
    label=f"{t:.3f}秒" if t>=0 else "動作前の待機"
    pen.text((17,9),f"瀬尾凪「説明」  {label}",font=font(27),fill=INK)
    pen.text((17,43),"同じ画角・同じナレーション  |  全身と袖の拡大",font=font(16),fill=INK)
    for i,(data,caption) in enumerate(((a,"v150 修正前"),(b,"v151 修正後"))):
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
        ys,xs=np.where(np.any(before!=after,axis=2))
        if len(xs):
            result[i]=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    return result


def transition_scores(raw):
    l,t,r,b=ROI
    area=raw[:,t:b,l:r].astype(np.int16)
    changes=np.abs(np.diff(area,axis=0)).mean(axis=(1,2,3))
    return {str(f):round(float(changes[f-1]),3) for f in (5,6,7,8,73,74,75,76)}


def main(p):
    runtime=package(p.base,p.work,p.out)
    assert all((runtime/"motions"/f.name).read_bytes()==f.read_bytes() for f in (p.base/"motions").glob("*.json"))
    raw=render_explain(runtime,p.work/"explain-audit",p.work,p.cubism)
    original=load_frames(p.standalone)
    diff=bounds(original,raw)
    assert set(diff)==FRAMES,diff
    assert all(178<=l<=r<=279 and 203<=t<=b<=415 for l,t,r,b in diff.values()),diff
    assert np.array_equal(raw[0],raw[-1])
    scores=[transition_scores(f) for f in (original,raw)]
    assert scores[1]["5"]<scores[0]["5"] and scores[1]["76"]<scores[0]["76"],scores
    assert max(scores[1][f] for f in ("5","6","7","8"))<max(scores[0][f] for f in ("5","6","7","8")),scores
    assert max(scores[1][f] for f in ("73","74","75","76"))<max(scores[0][f] for f in ("73","74","75","76")),scores
    rows=schedule(runtime)
    (p.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario=previous.preview_runtime.render(runtime,rows,p.work/"compare",p.work,p.cubism,"continuity-v151")
    previous_scenario=load_frames(p.continuity)
    scenario_diff=bounds(previous_scenario,scenario)
    assert set(scenario_diff)=={EXPLAIN_START+f for f in FRAMES},scenario_diff
    assert all(176<=l<=r<=282 and 199<=t<=b<=419 for l,t,r,b in scenario_diff.values()),scenario_diff
    preview=p.out/"preview"
    transition_sheet(original,raw,preview/"explain-transition-v150-v151.jpg")
    video(preview/"v150-v151-explain-wave-ritsu.mp4",p.voice,previous_scenario,scenario)
    write(preview/"verification.json",{
        "standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":diff,"scenario_changed_bounds":scenario_diff,
        "comparison_region_px":ROI,"successive_rgb_mae":scores,"motion_files_identical":True,
        "audio_excerpt_start_s":VIDEO_START/30,"gesture_start_s":EXPLAIN_START/30,
    })
    print(scores,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
