"""Author a continuous comparison performance and package the v114 runtime."""
import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
from shutil import copy2, copytree
import sys
import uuid
from zipfile import ZipFile, ZIP_DEFLATED

import cv2
import numpy as np

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-phase-2-5/source"))
from compare_baseline import keys, previous

OLD="nagi-fullbody-new-art-v3-tracking-v113"
NEW="nagi-fullbody-new-art-v3-tracking-v114"
SAMPLE=previous.preview_runtime.sample
FPS=30
STAGES=(("wave",15),("explain",105),("bow",198),("shift",287),("TurnCheck",398))
END=566
CLIP="ContinuityCheck.motion3.json"
NARRATION=DEV/"front-separation/nagi-narration-v2-accent-v3-full-sync/runtime/nagi-narration-v2-accent-v3-full-sync.motion3.json"
EYES=("ParamEyeLOpen","ParamEyeROpen")
MOUTH=("ParamMouthOpenY","ParamMouthForm")
STYLES=(
    (12,36,60,88,"少し考える",1.0),
    (101,119,131,157,"静かに驚く",.5),
    (157,172,185,198,"安心して笑う",.68),
    (258,276,283,295,"微笑む",.55),
    (306,327,354,379,"少し困る",.65),
    (397,415,462,494,"少し考える",.65),
)
POSES={"wave":(8,36,53),"explain":(25,),"bow":(37,50),"shift":(17,37),"TurnCheck":(17,64)}
BLINKS=((46,1,1),(89,1,1),(132,1,0),(180,0,1),(220,1,1),(290,1,1),(344,1,1),
        (380,1,1),(445,1,1),(493,1,1),(516,1,1))
AUDIO_CREDIT="VOICEVOX:波音リツ"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def ease(u):
    t=float(np.clip(u,0,1))
    return t*t*t*(10+t*(-15+6*t))


def hold(frame,start,peak,stay,end):
    return ease((frame-start)/(peak-start))*ease((end-frame)/(end-stay))


def track(ident,values):
    curve={"Target":"Parameter","Id":ident,"Segments":[0,round(values[0],6)]}
    for f,value in enumerate(values[1:],1):
        curve["Segments"].extend((0,round(f/FPS,8),round(value,6)))
    return curve


def clip(rows, keep_steps=()):
    curves=[]
    for ident in rows[0]:
        curve=track(ident,[row[ident] for row in rows])
        if ident in keep_steps:
            for i in range(2,len(curve["Segments"]),3):
                curve["Segments"][i]=2
        curves.append(curve)
    n=len(rows)-1
    return {"Version":3,"Meta":{"Duration":n/FPS,"Fps":FPS,"Loop":False,
             "AreBeziersRestricted":True,"CurveCount":len(curves),"TotalSegmentCount":n*len(curves),
             "TotalPointCount":(n+1)*len(curves),"UserDataCount":0,"TotalUserDataSize":0,
             "FadeInTime":0,"FadeOutTime":0},"Curves":curves}


def adjusted_turn(base):
    # Gradually put the two time-specific illustrations on their intended sides.
    # Maintain the original amplitude limits and the neutral first/last frames.
    source=base["Curves"][0]
    n=round(base["Meta"]["Duration"]*FPS)
    targets=((17,18,-.20),(64,20,.38))
    values=[]
    for f in range(n+1):
        adjust=sum(amount*ease(1-abs(f-peak)/span) for peak,span,amount in targets)
        values.append(float(np.clip(SAMPLE(source,f/FPS)+adjust,-16,16)))
    values=cv2.GaussianBlur(np.asarray(values).reshape(1,-1),(0,0),3.4).ravel()
    values[0]=values[-1]=0
    return clip([{"ParamAngleX":x} for x in values])


def schedule(runtime):
    styles=keys(runtime)
    motions={name:read(runtime/"motions"/f"{name}.motion3.json") for name,_ in STAGES}
    approved={c["Id"]:c for c in read(NARRATION)["Curves"] if c["Id"] in (*MOUTH,"ParamEyeBallX","ParamEyeBallY")}
    inputs=[]
    template=previous.row(ParamNagiBowEyeClose=0,ParamNagiThinking=0)
    for f in range(END+1):
        t=f/FPS
        row=dict(template)
        if t<=13.002667:
            row.update({ident:SAMPLE(curve,t) for ident,curve in approved.items()})
        for start,peak,stay,end,style,value in STYLES:
            factor=hold(f,start,peak,stay,end)*value
            if factor<=0:
                continue
            for ident,offset in styles[style].items():
                if ident not in MOUTH:
                    row[ident]+=offset*factor
        for j,ident in enumerate(EYES):
            row[ident]=1-max(width[j]*hold(f,at-4,at-1,at+1,at+5)
                            for at,*width in BLINKS)
        for name,start in STAGES:
            motion=motions[name]
            elapsed=(f-start)/FPS
            if 0<=elapsed<=motion["Meta"]["Duration"]:
                row.update({c["Id"]:SAMPLE(c,elapsed) for c in motion["Curves"] if c["Target"]=="Parameter"})
        # After the original narration has ended, show the full open key and
        # return to rest. This is a silent control check, outside the speech.
        row["ParamMouthOpenY"]=max(row["ParamMouthOpenY"],hold(f,504,532,540,557))
        inputs.append(row)
    return inputs


def hotkey(cfg):
    hotkey=deepcopy(cfg["Hotkeys"][0])
    hotkey.update(Name="全姿勢・音声確認",HotkeyID=uuid.uuid5(uuid.NAMESPACE_DNS,"nagi-continuity-check").hex,
                  File=CLIP,Triggers={"Trigger1":"F9","Trigger2":"","Trigger3":"","ScreenButton":6})
    return hotkey


def setup_check(base, folder, label):
    if base.resolve()!=folder.resolve():
        copytree(base,folder,dirs_exist_ok=True)
    cfg_path=next(folder.glob("*.vtube.json"))
    config=read(cfg_path)
    config["Name"]=label
    config["ModelID"]=uuid.uuid5(uuid.NAMESPACE_DNS,label).hex
    config["SavedModelPosition"]={"PositionX":0,"PositionY":0,"Rotation":0,"Size":0.35}
    config["Hotkeys"]=[h for h in config["Hotkeys"] if h["File"]!=CLIP]
    config["Hotkeys"].append(hotkey(config))
    write(cfg_path,config)
    return config


def package(base,export,runtime,check_before):
    runtime.mkdir(parents=True,exist_ok=True)
    model=read(base/f"{OLD}.model3.json")
    cfg=read(base/f"{OLD}.vtube.json")
    model["FileReferences"]["Moc"]=f"{NEW}.moc3"
    cfg["Name"]=cfg["Name"].removesuffix("113")+"114"
    cfg["ModelID"]=hashlib.md5(NEW.encode(),usedforsecurity=False).hexdigest()
    cfg["FileReferences"]["Model"]=f"{NEW}.model3.json"
    cfg["Hotkeys"].append(hotkey(cfg))
    model["FileReferences"]["Motions"]["全姿勢・音声確認"]=[{
        "File":f"motions/{CLIP}","FadeInTime":0,"FadeOutTime":0}]
    write(runtime/f"{NEW}.model3.json",model)
    write(runtime/f"{NEW}.vtube.json",cfg)
    copy2(export/f"{NEW}.moc3",runtime)
    for name in model["FileReferences"]["Textures"]:
        copy2(export/name,runtime)
    for folder in ("motions","expressions"):
        copytree(base/folder,runtime/folder,dirs_exist_ok=True)
    copy2(base/"LICENSE.md",runtime)
    write(runtime/"motions/TurnCheck.motion3.json",adjusted_turn(read(base/"motions/TurnCheck.motion3.json")))
    for name in ("Think","Surprised"):
        path=runtime/"expressions"/f"{name}.exp3.json"
        exp=read(path)
        exp.update(FadeInTime=.34,FadeOutTime=.39)
        write(path,exp)
    write(runtime/"motions"/CLIP,clip(schedule(runtime),("ParamNagiTrackingFrame",)))
    setup_check(base,check_before,"Nagi v113 Continuity Check")
    write(check_before/"motions"/CLIP,clip(schedule(base),("ParamNagiTrackingFrame",)))
    with ZipFile(export/f"{NEW}-VTS.zip","w",ZIP_DEFLATED) as zipfile:
        for path in sorted(runtime.rglob("*")):
            if path.is_file():
                zipfile.write(path,Path(NEW)/path.relative_to(runtime))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("base","export","runtime","check_before"):
        parser.add_argument(field,type=Path)
    package(**vars(parser.parse_args()))
