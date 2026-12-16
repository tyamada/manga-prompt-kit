"""Package v156 and verify that only the Explain 02 only fine rear-hair ink changes."""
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

OLD="nagi-fullbody-new-art-v3-tracking-v155"
NEW="nagi-fullbody-new-art-v3-tracking-v156"
PANEL=(1240,730)
FULL=(55,26,578,937)
DETAIL=(133,182,376,451)
FRAMES=set(range(22,30))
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
    vts["Name"]=vts["Name"].removesuffix("155")+"156"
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


def reference_sheet(a,b,out):
    art=body_image("explain-02")[0]
    before,after=(Image.fromarray(seq[25]) for seq in (a,b))
    overlays=[outline(art,version) for version in (before,after)]
    canvas=Image.new("RGB",(1240,752),BG)
    pen=ImageDraw.Draw(canvas)
    pen.text((16,10),"瀬尾凪「説明」0.833秒  原画「説明02」との照合",font=font(26),fill=INK)
    pen.text((17,45),"重ね合わせ：青緑 原画 ／ 朱 モデル",font=font(16),fill=INK)
    for i,(label,image) in enumerate(zip(("原画","v155","v156","原画とv155","原画とv156"),
                                         (art,before,after,*overlays),strict=True)):
        x=14+i*246
        pen.text((x,76),label,font=font(18),fill=INK)
        fitted(canvas,image,(x,105,234,363),FULL)
        fitted(canvas,image,(x,492,234,216),(218,355,257,408))
    pen.text((16,723),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(15),fill=INK)
    canvas.save(out,quality=95,subsampling=0)


def board(a,b,frame):
    canvas=Image.new("RGB",PANEL,BG)
    pen=ImageDraw.Draw(canvas)
    t=(frame-EXPLAIN_START)/30
    label=f"{t:.3f}秒" if t>=0 else "動作前の待機"
    pen.text((17,9),f"瀬尾凪「説明」  {label}",font=font(27),fill=INK)
    pen.text((17,43),"同じ画角・同じナレーション  |  全身と袖の拡大",font=font(16),fill=INK)
    for i,(data,caption) in enumerate(((a,"v155 修正前"),(b,"v156 修正後"))):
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


def main(p):
    runtime=package(p.base,p.work,p.out)
    assert all((runtime/"motions"/f.name).read_bytes()==f.read_bytes() for f in (p.base/"motions").glob("*.json"))
    raw=render_explain(runtime,p.work/"explain-audit",p.work,p.cubism)
    original=load_frames(p.standalone)
    diff=bounds(original,raw)
    assert set(diff)<=FRAMES and 25 in diff,diff
    assert all(222<=l<=r<=254 and 359<=t<=b<=398 for l,t,r,b in diff.values()),diff
    assert np.array_equal(raw[0],raw[-1])
    regions={"fingers":(171,306,211,356),"rear_hair":(196,363,259,433)}
    art=body_image("explain-02")[0]
    measures={key:[stat(art,Image.fromarray(seq[25]),region) for seq in (original,raw)]
              for key,region in regions.items()}
    assert np.array_equal(original[:,306:355,171:211],raw[:,306:355,171:211])
    old_hair,new_hair=measures["rear_hair"]
    assert all(old_hair[m]==new_hair[m] for m in ("iou_pct","edge_mean_px","edge_p95_px","edge_max_px")),measures
    slices=((364,375,230.),(367,377,244.5))
    widths=[]
    for first,last,center in slices:
        xs=np.linspace(center-3.2,center+3.2,81)
        def equivalent_width(image):
            result=[]
            for row in image[first:last,:,0]:
                values=np.interp(xs,np.arange(row.size),row)
                baseline=np.linspace(values[0],values[-1],len(values))
                deficit=np.maximum(baseline-values,0)
                result.append(np.trapezoid(deficit,xs)/max(1,deficit.max()))
            return round(float(np.mean(result)),3)
        widths.append({"row_range_inclusive":[first,last-1],"x_center":center,
                       "explain02_v155_v156_px":[equivalent_width(im) for im in (np.asarray(art),original[25],raw[25])]})
    errors=[sum(abs(row["explain02_v155_v156_px"][0]-row["explain02_v155_v156_px"][i])
                for row in widths) for i in (1,2)]
    assert errors[1]<errors[0],widths
    peaks=[round(float(np.abs(np.diff(seq[21:31,357:432,193:274].astype(np.int16),axis=0)).mean(axis=(1,2,3)).max()),3)
           for seq in (original,raw)]
    assert peaks[1]<=peaks[0]*1.05,peaks
    assert np.array_equal(original[:22],raw[:22]) and np.array_equal(original[30:],raw[30:])
    rows=schedule(runtime)
    (p.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario=previous.preview_runtime.render(runtime,rows,p.work/"compare",p.work,p.cubism,"continuity-v156")
    previous_scenario=load_frames(p.continuity)
    scenario_diff=bounds(previous_scenario,scenario)
    assert set(scenario_diff)=={EXPLAIN_START+f for f in diff},scenario_diff
    assert all(220<=l<=r<=256 and 357<=t<=b<=400 for l,t,r,b in scenario_diff.values()),scenario_diff
    preview=p.out/"preview"
    reference_sheet(original,raw,preview/"explain02-v155-v156-overlay.jpg")
    video(preview/"v155-v156-explain-wave-ritsu.mp4",p.voice,previous_scenario,scenario)
    write(preview/"verification.json",{
        "standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":diff,"scenario_changed_bounds":scenario_diff,
        "explain02_frame_25_metrics":measures,"hair_adjacent_rgb_mae_peak":peaks,"stroke_equivalent_width":widths,"motion_files_identical":True,
        "audio_excerpt_start_s":VIDEO_START/30,"gesture_start_s":EXPLAIN_START/30,
    })
    print(measures,peaks,widths,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
