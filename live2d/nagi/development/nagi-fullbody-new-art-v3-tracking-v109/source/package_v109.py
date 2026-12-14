"""Create a VTube Studio runtime with a button to restore full-body framing."""
import argparse
import hashlib
import json
from pathlib import Path
from shutil import copy2
from zipfile import ZIP_DEFLATED, ZipFile

OLD = "nagi-fullbody-new-art-v3-tracking-v108"
NEW = "nagi-fullbody-new-art-v3-tracking-v109"
STARTUP_SCALE = .78
FULL_BODY_BUTTON = 5


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def package(previous, output, archives):
    output.mkdir(parents=True,exist_ok=True)
    archives.mkdir(parents=True,exist_ok=True)
    for asset in sorted(previous.rglob("*")):
        if not asset.is_file() or asset.name in (f"{OLD}.model3.json",f"{OLD}.vtube.json"):
            continue
        relative = asset.relative_to(previous)
        if relative.name == f"{OLD}.moc3":
            relative = relative.with_name(f"{NEW}.moc3")
        destination = output/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        copy2(asset,destination)

    model = read_json(previous/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    write_json(output/f"{NEW}.model3.json",model)
    config = read_json(previous/f"{OLD}.vtube.json")
    config["Name"] = config["Name"].removesuffix("108")+"109"
    config["ModelID"] = hashlib.md5(NEW.encode("ascii"),usedforsecurity=False).hexdigest()
    config["ModelFolder"] = "<VTS_MODEL_BASE_PATH_PLACEHOLDER>"
    config["FileReferences"]["Model"] = f"{NEW}.model3.json"
    scale = config["SavedModelPosition"]["Scale"]
    scale.update(x=STARTUP_SCALE,y=STARTUP_SCALE)
    settings = config.get("HotkeySettings") or {
        "UseKeyboardHotkeys": True,
        "SendOnScreenHotkeysToPC": True,
        "OnScreenHotkeyAlpha": 75,
    }
    settings["UseOnScreenHotkeys"] = True
    config["HotkeySettings"] = settings
    hotkeys = config["Hotkeys"]
    if any(hotkey["Triggers"].get("ScreenButton") == FULL_BODY_BUTTON for hotkey in hotkeys):
        raise ValueError("The full-body framing button conflicts with an existing hotkey.")
    hotkeys.append({
        "HotkeyID": hashlib.md5(f"{NEW}:full-body".encode("ascii"),usedforsecurity=False).hexdigest(),
        "Name": "全身表示",
        "Action": "MoveModel",
        "File": "",
        "Folder": "",
        "Position": {"X":0.0,"Y":0.0,"Z":STARTUP_SCALE,"Rotation":0.0},
        "Triggers": {"Trigger1":"","Trigger2":"","Trigger3":"","ScreenButton":FULL_BODY_BUTTON},
        "IsGlobal": False,
        "IsActive": True,
        "FadeSecondsAmount": .25,
        "OnScreenHotkeyColor": {"r":1.0,"g":1.0,"b":1.0,"a":1.0},
    })
    write_json(output/f"{NEW}.vtube.json",config)

    with ZipFile(archives/f"{NEW}-VTS.zip","w",ZIP_DEFLATED) as zip_file:
        for file in sorted(output.rglob("*")):
            if file.is_file():
                zip_file.write(file,Path(NEW)/file.relative_to(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous_runtime",type=Path)
    parser.add_argument("runtime",type=Path)
    parser.add_argument("archives",type=Path)
    args = parser.parse_args()
    package(args.previous_runtime,args.runtime,args.archives)
