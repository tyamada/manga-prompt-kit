"""Package and inspect the v13 edit in Cubism Core using one fixed camera."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
import uuid
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from prepare_turn_art import ANGLES, BOX, get_art, stem

ROOT = Path(__file__).resolve().parents[1]
V12 = ROOT.with_name(ROOT.name[:-2]+"12")
DEVELOPMENT = ROOT.parent
sys.path[:0] = [str(DEVELOPMENT/"nagi-fullbody-new-art-v1"/"source"),
                str(DEVELOPMENT/"nagi-fullbody-new-art-v3-tracking-v1"/"source")]
import preview_runtime
from preview_tracking import row as base_row


def row(**values):
    return base_row(ParamNagiThoughtLip=0,ParamNagiSurprise=0) | values

OUT = ROOT / "preview"
BG = "#f4f5f8"
FACE = (219, 44, 424, 299)
NAMES = ("Neutral","Think","Surprised","Relieved","Smile","Concern")
LABELS = ("通常顔","少し考える","静かに驚く","安心して笑う","微笑む","少し困る")
ADDITIONS = {
    "Neutral": {},
    "Smile": {"ParamMouthSmile":.9,"ParamEyeLSmile":.47,"ParamEyeRSmile":.47,
              "ParamBrowLY":.11,"ParamBrowRY":.11},
    "Concern": {"ParamNagiThoughtLip":.56,"ParamBrowLY":.63,"ParamBrowRY":.27,
                "ParamEyeBallY":.2},
}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def package(work):
    original=V12/"runtime"
    target=ROOT/"runtime"
    target.mkdir(exist_ok=True)
    ref=read(original/(V12.name+".model3.json"))
    files=ref["FileReferences"]
    textures=sorted(work.glob("texture_*.png"),key=lambda p:int(p.stem.split("_")[-1]))
    files["Moc"]=ROOT.name+".moc3"
    files["Textures"]=[p.name for p in textures]
    for src in [work/files["Moc"],*textures]:
        copyfile(src,target/src.name)
    for path in original.glob("motions/*.json"):
        (target/"motions").mkdir(exist_ok=True)
        copyfile(path,target/"motions"/path.name)
    expressions={}
    for idx,name in enumerate(NAMES):
        item=f"expressions/{name}.exp3.json"
        if name in ADDITIONS:
            params=[{"Id":key,"Value":value,"Blend":"Add"} for key,value in ADDITIONS[name].items()]
            exp={"Type":"Live2D Expression","FadeInTime":.22,"FadeOutTime":.22,"Parameters":params}
        else:
            exp=read(original/item)
        expressions[name]={p["Id"]:p["Value"] for p in exp["Parameters"]}
        write(target/item,exp)
    files["Expressions"]=[{"Name":label,"File":f"expressions/{name}.exp3.json"}
                          for name,label in zip(NAMES,LABELS)]
    # Three explicit center samples let the operator verify both returns.
    turns=(0,-16,0,16,0)
    points=[0,turns[0]]
    for i,x in enumerate(turns[1:],1):
        points += [1,i*.8-.55,turns[i-1],i*.8-.25,x,i*.8,x]
    m={"Version":3,"Meta":{"Duration":3.2,"Fps":30,"Loop":False,"AreBeziersRestricted":False,
        "CurveCount":1,"TotalSegmentCount":4,"TotalPointCount":13,
        "UserDataCount":0,"TotalUserDataSize":0},
        "Curves":[{"Target":"Parameter","Id":"ParamAngleX","Segments":points}]}
    write(target/"motions"/"TurnCheck.motion3.json",m)
    files["Motions"]["左右往復 確認"]=[{"File":"motions/TurnCheck.motion3.json","FadeInTime":0,"FadeOutTime":0}]
    write(target/(ROOT.name+".model3.json"),ref)
    vts_config(target)
    license=DEVELOPMENT.parent/"LICENSE.md"
    copyfile(license,target/"LICENSE.md")
    return original,target,expressions


def vts_config(target):
    seed=DEVELOPMENT/"nagi-fullbody-new-art-v1/runtime/nagi-fullbody-new-art-v1"
    previous=read(next(seed.glob("*.vtube.json")))
    identifier=lambda text:uuid.uuid5(uuid.NAMESPACE_URL,ROOT.name+"/"+text).hex
    previous["Name"]="瀬尾凪 全身原画v3 表情・追従 v13"
    previous["ModelID"]=identifier("model")
    previous["FileReferences"]["Model"]=ROOT.name+".model3.json"
    previous["ModelFolder"]=ROOT.name
    for track in previous["ParameterSettings"]:
        if track["OutputLive2D"]=="ParamAngleX":
            track["OutputRangeLower"]=-16
            track["OutputRangeUpper"]=16
    template=previous["Hotkeys"][0]
    for hotkey in previous["Hotkeys"]:
        hotkey["HotkeyID"]=identifier(hotkey["File"])
        hotkey["Folder"]="motions"
    for i,(name,caption) in enumerate(zip(NAMES,LABELS),1):
        key=dict(template)
        key.update(HotkeyID=identifier(name),Name=caption,
                   Action="ToggleExpression",File=f"{name}.exp3.json",Folder="expressions",
                   Triggers={"Trigger1":f"F{i}","Trigger2":"","Trigger3":"","ScreenButton":0},
                   FadeSecondsAmount=.22)
        previous["Hotkeys"].append(key)
    previous["Hotkeys"].append(dict(template,HotkeyID=identifier("turn"),Name="左右往復 確認",
        File="TurnCheck.motion3.json",Folder="motions",
        Triggers={"Trigger1":"F7","Trigger2":"","Trigger3":"","ScreenButton":0}))
    write(target/(ROOT.name+".vtube.json"),previous)


def fonts():
    windows = Path("C:/Windows/Fonts")
    return {n:ImageFont.truetype(str(windows/"YuGothM.ttc"), n) for n in (15,18,22,27)}


def sheet(frames, fonts):
    w,h=170,219
    image=Image.new("RGB",(9*w+93,6*h+74),BG)
    d=ImageDraw.Draw(image)
    d.text((12,10),"瀬尾凪　表情・追従 v13　6表情 × 9方向",font=fonts[27],fill="#19263b")
    for n,a in enumerate(ANGLES):
        d.text((105+n*w,47),f"{a:+d}°",font=fonts[18],fill="#19263b")
    for i,label in enumerate(LABELS):
        d.text((8,79+i*h),label,font=fonts[15],fill="#19263b")
        for j in range(9):
            tile=Image.fromarray(frames[i*9+j]).crop(FACE)
            image.paste(tile.resize((166,206),Image.Resampling.LANCZOS),(95+j*w,68+i*h))
    image.save(OUT/"v13-six-expression-nine-directions.jpg",quality=91)


def original_overlay(frames, fonts):
    w=180
    height=158
    image=Image.new("RGB",(w*9,3*height+56),BG)
    d=ImageDraw.Draw(image)
    d.text((12,9),"上から 原画・v13・重ね合わせ　各方向の共通画角",font=fonts[22],fill="#19263b")
    for i,(a,source,_) in enumerate(get_art()):
        ref=Image.fromarray(source).crop(BOX)
        core=Image.fromarray(frames[i]).crop(BOX)
        d.text((i*w+8,36),f"{a:+d}°",font=fonts[15],fill="#19263b")
        for j,tile in enumerate((ref,core,Image.blend(ref,core,.5))):
            image.paste(tile.resize((w-6,152),Image.Resampling.LANCZOS),(i*w+3,56+j*height))
    image.save(OUT/"v13-nine-direction-original-overlay.jpg",quality=92)


def middle_art_sheet(fonts):
    layers=("registered","underpaint","rear-hair","face-ear-neck","fringe","eye-near",
            "eye-far","brow-near","brow-far","closed-mouth")
    labels=("原画","下塗り","後ろ髪","顔・耳・首","前髪",
            "手前の目","奥の目","手前の眉","奥の眉","閉じ口")
    w,h=140,145
    image=Image.new("RGB",(w*len(layers)+72,4*h+68),BG)
    d=ImageDraw.Draw(image)
    d.text((12,9),"瀬尾凪　中間4方向の原画と仮分割",font=fonts[22],fill="#19263b")
    for j,label in enumerate(labels):
        d.text((72+j*w,39),label,font=fonts[15],fill="#19263b")
    for i,angle in enumerate((-12,-4,4,12)):
        code=stem(angle)
        d.text((10,68+i*h),f"{angle:+d}°",font=fonts[18],fill="#19263b")
        for j,name in enumerate(layers):
            path=(ROOT/"art/registered"/(code+".png") if j==0 else
                  ROOT/"art/parts"/code/(name+".png"))
            tile=Image.open(path).convert("RGBA").resize((136,119),Image.Resampling.LANCZOS)
            image.paste(tile,(72+j*w,68+i*h),tile)
    image.save(OUT/"v13-intermediate-art-and-parts.jpg",quality=91)


def source_handoffs(frames, cuts, fonts):
    w,h=166,165
    image=Image.new("RGB",(w*len(cuts)+55,3*h+70),BG)
    d=ImageDraw.Draw(image)
    d.text((10,9),"切り替え付近の比較　上から切り替え直前・直後・差分",font=fonts[22],fill="#19263b")
    outline=[]
    def rgb_crop(frame):
        return np.asarray(Image.fromarray(frame).crop((210,44,436,232)))
    for i,angle in enumerate(cuts):
        x=55+i*w
        d.text((x+6,43),f"{angle:+g}°",font=fonts[15],fill="#19263b")
        first,second=map(rgb_crop,frames[2*i:2*i+2])
        diff=np.max(abs(first.astype("int16")-second),axis=2)
        heat=np.dstack((255*np.ones_like(diff),255-diff,255-diff)).astype("uint8")
        a=np.max(abs(first.astype("int16")-[244,245,248]),axis=2)>24
        b=np.max(abs(second.astype("int16")-[244,245,248]),axis=2)>24
        outline.append({"cut_degrees":angle,
                        "silhouette_difference_pixels":int(np.logical_xor(a,b).sum())})
        for j,array in enumerate((first,second,heat)):
            tile=Image.fromarray(array).resize((160,145),Image.Resampling.LANCZOS)
            image.paste(tile,(x,67+j*h))
    image.save(OUT/"v13-source-handoffs.jpg",quality=92)
    return outline


def run_video(before,after,fonts,fps):
    width,height=768,496
    command=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
             "-s",f"{width}x{height}","-framerate",str(fps),"-i","-","-c:v","libx264",
             "-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"v12-v13-six-expression-turns.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as ff:
        for i,(old,new) in enumerate(zip(before,after,strict=True)):
            page=Image.new("RGB",(width,height),"#182132")
            d=ImageDraw.Draw(page)
            d.text((19,8),"瀬尾凪　v12 / v13　同じ画角で左右往復",font=fonts[22],fill="white")
            for j,(version,frame) in enumerate(zip(("v12","v13"),(old,new))):
                roi=Image.fromarray(frame).crop((190,39,452,351))
                page.paste(roi.resize((360,429),Image.Resampling.LANCZOS),(j*381+13,39))
                d.text((j*381+22,44),version,font=fonts[18],fill="#182132")
            label=LABELS[i//(fps*4+1)]
            d.text((18,469),f"{label}　　瀬尾凪 / こまいろ日和　CC BY 4.0",font=fonts[18],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Cannot encode v13 preview")


def make_zip(runtime, archive):
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as out:
        for path in sorted(runtime.rglob("*")):
            if not path.is_file():
                continue
            destination=ROOT.name+"/"+path.name
            if path.name.endswith(".model3.json"):
                model=read(path)
                for item in model["FileReferences"]["Expressions"]:
                    item["File"]=Path(item["File"]).name
                for items in model["FileReferences"]["Motions"].values():
                    for item in items:
                        item["File"]=Path(item["File"]).name
                out.writestr(destination,json.dumps(model,ensure_ascii=False,indent=2)+"\n")
            elif path.name.endswith(".vtube.json"):
                config=read(path)
                for item in config["Hotkeys"]:
                    item["Folder"]=""
                out.writestr(destination,json.dumps(config,ensure_ascii=False,indent=2)+"\n")
            else:
                out.write(path,destination)
    with zipfile.ZipFile(archive) as package:
        assert package.testzip() is None
        base=ROOT.name+"/"
        with package.open(base+ROOT.name+".model3.json") as stream:
            references=json.load(stream)["FileReferences"]
        paths=[references["Moc"],*references["Textures"]]
        paths.extend(item["File"] for item in references["Expressions"])
        paths.extend(item["File"] for group in references["Motions"].values() for item in group)
        assert all(base+path in package.namelist() for path in paths)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--quick",action="store_true")
    p.add_argument("--package-only",action="store_true")
    args=p.parse_args()
    fonts_by_size=fonts()
    OUT.mkdir(exist_ok=True)
    old,new,expressions=package(args.work)
    if args.package_only:
        make_zip(new,args.work/(ROOT.name+"-VTS.zip"))
        return
    def render(runtime,rows,tag):
        return preview_runtime.render(runtime,rows,args.work,args.work,args.cubism,tag)
    all_faces=render(new,[row(ParamAngleX=a,**expr) for expr in expressions.values()
                            for a in ANGLES],"v13-six-directions")
    sheet(all_faces,fonts_by_size)
    original_overlay(all_faces,fonts_by_size)
    middle_art_sheet(fonts_by_size)
    if args.quick:
        return
    fps=15
    count=4*fps+1
    timeline=[]
    for expr in expressions.values():
        for i in range(count):
            t=i/fps
            angle=0 if i in (0,count//2,count-1) else -16*math.sin(math.pi*t/2)
            motion=math.sin(math.tau*t/4)**2
            mouth=.64*math.sin(math.pi*t*3.5)**2*motion
            close_l=1-.98*math.exp(-((t-.82)/.085)**2)
            close_r=1-.98*math.exp(-((t-2.93)/.085)**2)
            gaze=.44*math.sin(math.tau*t/4)
            values=expr|{"ParamAngleX":angle,"ParamEyeLOpen":close_l,"ParamEyeROpen":close_r,
                "ParamMouthOpenY":mouth,"ParamEyeBallX":gaze}
            timeline.append(row(**values))
    before=render(old,timeline,"v13-six-before")
    after=render(new,timeline,"v13-six-after")
    run_video(before,after,fonts_by_size,fps)
    checks={}
    for i,expr in enumerate(LABELS):
        first, middle, last=after[i*count],after[i*count+count//2],after[(i+1)*count-1]
        checks[expr]={
            "start_equals_first_return":bool(np.array_equal(first,middle)),
            "start_equals_last_return":bool(np.array_equal(first,last)),
            "initial_frame_checksum":hashlib.sha256(first).hexdigest(),
        }
    # Exact equality applies to fixed-expression playback with all other
    # inputs (eye, gaze, mouth) reset. The comparison film varies those inputs.
    neutral_turn=[0,-16,0,16,0]
    samples=render(new,[row(ParamAngleX=a,**expr) for expr in expressions.values()
                       for a in neutral_turn],"v13-returns")
    for i,expr in enumerate(LABELS):
        first,middle,last=samples[5*i],samples[5*i+2],samples[5*i+4]
        checks[expr]["fixed_inputs_first_return_equal"]=bool(np.array_equal(first,middle))
        checks[expr]["fixed_inputs_second_return_equal"]=bool(np.array_equal(first,last))
        assert checks[expr]["fixed_inputs_first_return_equal"] and checks[expr]["fixed_inputs_second_return_equal"]
    cuts=tuple(i-.25 for i in range(-14,15,4))
    handoffs=render(new,[row(ParamAngleX=x+d) for x in cuts for d in (-.025,.025)],
                    "v13-source-handoffs")
    contour=source_handoffs(handoffs,cuts,fonts_by_size)
    body_pixels_equal=all(np.array_equal(frame[262:],samples[0,262:]) for frame in samples)
    assert body_pixels_equal
    count_checks=subprocess.check_output([str(args.cubism/"jre/bin/java.exe"),
        "-Djava.library.path="+str(args.cubism/"dll64"),"-cp",
        str(args.work)+";"+str(args.cubism/"lib/Live2DCubismCore.jar"),"VerifyTurn",
        str(new/(ROOT.name+".moc3"))],text=True)
    info={"single_source_owner_checks":int(count_checks.strip().splitlines()[-1]),
          "shared_body_rows_262_to_959_identical":body_pixels_equal,
          "handoff_samples":contour,"method":"Cubism Core, no camera, constant render camera","mac_vtube_studio":"not tested",
          "expression_returns":checks,"sample_count":len(timeline)}
    write(OUT/"v13-verification.json",info)
    make_zip(new,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    main()
