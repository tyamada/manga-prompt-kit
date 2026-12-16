"""Package v157 and verify that only the Explain 02 changes to the explaining hand, cuff, and rear hair."""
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
from prepare_v157 import register,NEW_ART,IDLE

OLD="nagi-fullbody-new-art-v3-tracking-v156"
NEW="nagi-fullbody-new-art-v3-tracking-v157"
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
    vts["Name"]=vts["Name"].removesuffix("156")+"157"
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
    for i,(label,image) in enumerate(zip(("原画","v156","v157","原画とv156","原画とv157"),
                                         (art,before,after,*overlays),strict=True)):
        x=14+i*246
        pen.text((x,76),label,font=font(18),fill=INK)
        fitted(canvas,image,(x,105,234,363),FULL)
        fitted(canvas,image,(x,492,234,216),(146,295,277,437))
    pen.text((16,723),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(15),fill=INK)
    canvas.save(out,quality=95,subsampling=0)


def board(a,b,frame):
    canvas=Image.new("RGB",PANEL,BG)
    pen=ImageDraw.Draw(canvas)
    t=(frame-EXPLAIN_START)/30
    label=f"{t:.3f}秒" if t>=0 else "動作前の待機"
    pen.text((17,9),f"瀬尾凪「説明」  {label}",font=font(27),fill=INK)
    pen.text((17,43),"同じ画角・同じナレーション  |  全身と袖の拡大",font=font(16),fill=INK)
    for i,(data,caption) in enumerate(((a,"v156 修正前"),(b,"v157 修正後"))):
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


def check_registration(registered,idle,preview):
    bg=(244,245,248,255)
    images=[]
    for rgba in (idle,registered):
        panel=Image.new("RGBA",rgba.size,bg)
        panel.alpha_composite(rgba)
        images.append(panel.convert("RGB"))
    # Apparent joint centers estimated from the sleeve seam, elbow fold, and wrist.
    marks=({"肩":(247,241),"ひじ":(231,365),"手首":(210,487)},
           {"肩":(264,239),"ひじ":(250,339),"手首":(211,340)})
    data=read(preview/"registration.json")
    names=("待機原画","新規原画 F025","重ね合わせ")
    board=Image.new("RGB",(1260,863),BG)
    pen=ImageDraw.Draw(board)
    pen.text((18,10),"瀬尾凪「説明」0.833秒  |  待機原画と同一キャンバス",font=font(27),fill=INK)
    pen.text((18,47),"頭頂と靴底を基準に位置合わせ  |  関節は衣装と手の境目からの目視推定",font=font(17),fill=INK)
    for i,(name,img) in enumerate(zip(names,(*images,Image.blend(*images,.5)),strict=True)):
        x=15+i*418
        y=106
        pen.text((x,76),name,font=font(20),fill=INK)
        dim=(401,602)
        board.paste(img.resize(dim,Image.Resampling.LANCZOS),(x,y))
        for j,items in enumerate(marks):
            if i<2 and j!=i:
                continue
            color=("#007e8d","#c23a47")[j]
            for label,(xx,yy) in items.items():
                a,b=x+xx*dim[0]/640,y+yy*dim[1]/960
                pen.ellipse((a-4,b-4,a+4,b+4),fill=color,outline="white",width=1)
                if i==0:
                    pen.text((a+8,b-9),label,font=font(16),fill=color)
                elif i==1:
                    offsets={"肩":(16,-7),"ひじ":(22,-25),"手首":(-76,15)}
                    tx,ty=offsets[label]
                    pen.line((a,b,a+tx*.7,b+ty*.7),fill=color,width=1)
                    pen.text((a+tx,b+ty),label,font=font(16),fill=color)
            feet=data[("idle","registered")[j]]["feet_xy"]
            for xx,yy in feet:
                a,b=x+xx*dim[0]/640,y+yy*dim[1]/960
                pen.line((a-13,b,a+13,b),fill=color,width=2)
        if i<2:
            feet=data[("idle","registered")[i]]["feet_xy"]
            pen.text((x,718),f"靴底（画面左／右）  Y = {feet[0][1]} ／ {feet[1][1]} px",font=font(16),fill=INK)
    pen.text((18,830),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(16),fill=INK)
    board.save(preview/"explain-0833-idle-alignment.jpg",quality=95,subsampling=0)
    data["right_arm_landmarks_render_px"]={"idle":marks[0],"registered":marks[1]}
    data["landmark_method"]="Visual estimated joint centers; not measured from rig pivots."
    write(preview/"registration.json",data)
    return images[1]


def main(p):
    runtime=package(p.base,p.work,p.out)
    assert all((runtime/"motions"/f.name).read_bytes()==f.read_bytes() for f in (p.base/"motions").glob("*.json"))
    raw=render_explain(runtime,p.work/"explain-audit",p.work,p.cubism)
    original=load_frames(p.standalone)
    diff=bounds(original,raw)
    assert set(diff)<=FRAMES and 25 in diff,diff
    assert all(146<=l<=r<=278 and 289<=t<=b<=441 for l,t,r,b in diff.values()),diff
    assert np.array_equal(raw[0],raw[-1])
    regions={"fingers":(148,300,217,366),"cuff":(210,315,248,366),"rear_hair":(202,365,271,435)}
    folder=p.out/"preview"
    registered,idle,_=register(NEW_ART,IDLE)
    art=check_registration(registered,idle,folder)
    measures={key:[stat(art,Image.fromarray(seq[25]),region) for seq in (original,raw)]
              for key,region in regions.items()}
    assert measures["fingers"][1]["iou_pct"]>measures["fingers"][0]["iou_pct"],measures
    assert measures["rear_hair"][1]["iou_pct"]>measures["rear_hair"][0]["iou_pct"],measures
    assert measures["cuff"][1]["shared_area_rgb_mae"]<measures["cuff"][0]["shared_area_rgb_mae"],measures
    peaks=[round(float(np.abs(np.diff(seq[21:31,292:440,148:276].astype(np.int16),axis=0)).mean(axis=(1,2,3)).max()),3)
           for seq in (original,raw)]
    assert np.array_equal(original[:,800:],raw[:,800:])
    rows=schedule(runtime)
    (p.work/"compare").mkdir(parents=True,exist_ok=True)
    scenario=previous.preview_runtime.render(runtime,rows,p.work/"compare",p.work,p.cubism,"continuity-v157")
    previous_scenario=load_frames(p.continuity)
    scenario_diff=bounds(previous_scenario,scenario)
    assert set(scenario_diff)=={EXPLAIN_START+f for f in diff},scenario_diff
    assert all(144<=l<=r<=280 and 287<=t<=b<=443 for l,t,r,b in scenario_diff.values()),scenario_diff
    preview=p.out/"preview"
    reference_sheet(original,raw,art,preview/"explain-0833-v156-v157-overlay.jpg")
    video(preview/"v156-v157-explain-wave-ritsu.mp4",p.voice,previous_scenario,scenario)
    write(preview/"verification.json",{
        "standalone_frames":len(raw),"scenario_frames":len(scenario),
        "standalone_changed_bounds":diff,"scenario_changed_bounds":scenario_diff,
        "new_art_frame_25_metrics":measures,"adjacent_rgb_mae_peak":peaks,"motion_files_identical":True,"feet_pixels_identical":True,"bounds_rgb_threshold":1,
        "audio_excerpt_start_s":VIDEO_START/30,"gesture_start_s":EXPLAIN_START/30,
    })
    print(measures,peaks,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out","standalone","continuity","voice","cubism"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
