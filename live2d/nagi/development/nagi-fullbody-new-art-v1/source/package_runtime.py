"""Package the new Nagi SDK 5.0 model and pose motions."""
import argparse
import json
import shutil
import uuid
import zipfile
from pathlib import Path

NAME = "nagi-fullbody-new-art-v1"
POSE = "ParamNagiArtPose"
ROOT = Path(__file__).resolve().parents[1]
NAGI = ROOT.parents[1]
V17 = NAGI / "development/nagi-fullbody-temple-v17/runtime/nagi-v17-fullbody"

# Timing starts in the global idle, enters each motion's identical idle,
# and ends in its identical idle before resetting the control to zero.
MOTIONS = {
    "wave": ("あいさつ", [(0,0),(.10,0),(.48,1),(.80,2),(1.07,3),(1.34,3.28),
                     (1.50,3),(1.85,4),(2.27,5),(2.40,5),(2.41,0),(2.55,0)]),
    "explain": ("説明", [(0,0),(.11,0),(.12,5),(.48,6),(.83,7),(1.20,8),
                       (1.66,8),(2.10,9),(2.53,10),(2.65,10),(2.66,0),(2.80,0)]),
    "bow": ("お礼", [(0,0),(.11,0),(.12,10),(.43,11),(.80,12),(1.24,13),
                    (1.53,13),(1.93,14),(2.37,15),(2.49,15),(2.5,0),(2.66,0)]),
    "shift": ("左右の重心移動", [(0,0),(.11,0),(.12,15),(.50,16),(.94,17),(1.26,17),
                              (1.76,18),(2.26,19),(2.57,19),(3.11,20),(3.24,20),(3.25,0),(3.40,0)]),
}

SUPPORTED = {
    "ParamAngleX", "ParamAngleY", "ParamAngleZ", "ParamBreath",
    "ParamBodyAngleX", "ParamBodyAngleY", "ParamBodyAngleZ",
    "ParamEyeLOpen", "ParamEyeROpen", "ParamEyeBallX", "ParamEyeBallY",
    "ParamBrowLY", "ParamBrowRY", "ParamMouthOpenY", "ParamMouthForm",
}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def motion(keyframes):
    segments = list(keyframes[0])
    for (t0,p0), (t1,p1) in zip(keyframes,keyframes[1:]):
        same_idle = abs(p0-p1) > 4
        if p0 == p1 or same_idle:
            segments += [2 if same_idle else 0, t1, p1]
        else:
            dt = (t1-t0)/3
            segments += [1, round(t0+dt,5), p0, round(t1-dt,5), p1, t1, p1]
    changes = sum(p0 != p1 and abs(p0-p1)<=4 for (_,p0),(_,p1) in zip(keyframes,keyframes[1:]))
    meta = dict(Duration=keyframes[-1][0],Fps=60,Loop=False,AreBeziersRestricted=True,
                CurveCount=1,TotalSegmentCount=len(keyframes)-1,
                TotalPointCount=len(keyframes)+2*changes,UserDataCount=0,TotalUserDataSize=0,
                FadeInTime=0,FadeOutTime=0)
    return {"Version":3,"Meta":meta,"Curves":[{"Target":"Parameter","Id":POSE,"Segments":segments}]}


def build(folder):
    runtime = ROOT / "runtime" / NAME
    atlas = runtime / f"{NAME}.2048"
    atlas.mkdir(parents=True,exist_ok=True)
    art = ROOT / "artifacts"
    art.mkdir(exist_ok=True)
    shutil.copy2(folder / f"{NAME}.cmo3",art)
    for extension in ("moc3", "cdi3.json"):
        shutil.copy2(folder / f"{NAME}.{extension}",runtime)
    textures = []
    for source in sorted(folder.glob("texture_*.png"), key=lambda p: int(p.stem.rsplit("_",1)[1])):
        number = int(source.stem.rsplit("_",1)[1])
        target = atlas / f"atlas_{number:02}.png"
        shutil.copy2(source,target)
        textures.append(target.relative_to(runtime).as_posix())
    moc = (runtime / (NAME + ".moc3")).read_bytes()
    if moc[:4] != b"MOC3" or moc[4] != 5 or not textures:
        raise ValueError("An SDK 5.0 export with at least one texture is required")
    references = {"Moc":NAME+".moc3","Textures":textures,"DisplayInfo":NAME+".cdi3.json","Motions":{"Gestures":[]}}
    config = json.loads((V17/"nagi-v17-fullbody.vtube.json").read_text(encoding="utf-8"))
    config["Name"] = "瀬尾凪 新規全身原画 v1"
    config["ModelID"] = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/tyamada/manga-prompt-kit/"+NAME).hex
    config["ModelFolder"] = NAME
    config["FileReferences"]["Model"] = NAME + ".model3.json"
    config["ModelPositionMovement"]["Use"] = False
    # Keep the VTS ranges within the new artwork's key domain.
    parameters = []
    for item in config["ParameterSettings"]:
        output = item["OutputLive2D"]
        if output == "ParamMouthSmile":
            item.update(OutputLive2D="ParamMouthForm", InputRangeLower=.15,
                        InputRangeUpper=.85, OutputRangeLower=0, OutputRangeUpper=.85)
        if output in {"ParamEyeLOpen","ParamEyeROpen","ParamMouthOpenY"}:
            item["OutputRangeUpper"] = 1
        if item["OutputLive2D"] in SUPPORTED:
            parameters.append(item)
    config["ParameterSettings"] = parameters
    config["Hotkeys"] = []
    for i,(key,(label,frames)) in enumerate(MOTIONS.items(),1):
        file = key + ".motion3.json"
        write(runtime/file,motion(frames))
        references["Motions"]["Gestures"].append({"File":file,"FadeInTime":0,"FadeOutTime":0})
        config["Hotkeys"].append({
            "HotkeyID":uuid.uuid5(uuid.NAMESPACE_URL,NAME+"/"+key).hex,
            "Name":label,"Action":"TriggerAnimation","File":file,"Folder":"",
            "Triggers":{"Trigger1":f"N{i}","Trigger2":"","Trigger3":"","ScreenButton":i},
            "IsGlobal":False,"IsActive":True,"StopsOnLastFrame":False,
            "DeactivateAfterKeyUp":False,"DeactivateAfterSeconds":False,"FadeSecondsAmount":0,
        })
    write(runtime/(NAME+".model3.json"),{"Version":3,"FileReferences":references,
        "Groups":[{"Target":"Parameter","Name":"EyeBlink","Ids":["ParamEyeLOpen","ParamEyeROpen"]},
                  {"Target":"Parameter","Name":"LipSync","Ids":["ParamMouthOpenY"]}]})
    write(runtime/(NAME+".vtube.json"),config)
    (runtime/"LICENSE.md").write_text(
        (NAGI/"LICENSE.md").read_text(encoding="utf-8"),encoding="utf-8",newline="\n")
    package = art / (NAME+"-vts-sdk50.zip")
    with zipfile.ZipFile(package,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for path in sorted(runtime.rglob("*")):
            if path.is_file():
                archive.write(path, Path(NAME)/path.relative_to(runtime))
    with zipfile.ZipFile(package) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP failed its CRC test")
    return runtime


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build_directory",type=Path)
    print(build(parser.parse_args().build_directory))
