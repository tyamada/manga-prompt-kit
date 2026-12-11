"""Replay the unchanged v20 animation files in a local VTube Studio copy."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import time
from uuid import NAMESPACE_URL, uuid5

from vts_api import Client, PLUGIN, load_model

VERSION = "koyomi-art-revision-v20"
REVIEW = VERSION + "-native-check"
ORDER = ("wave", "point", "fist", "gesture-present", "gesture-thanks",
         "introduction", "gestures-showcase", "idle-weight")
VOICED = {"introduction", "gestures-showcase"}
TRACK = {
    "ParamMouthOpenY", "ParamEyeLOpen", "ParamEyeROpen", "ParamAngleZ",
    "ParamRigShoulderR", "ParamRigShoulderL", "ParamRigElbowR",
    "ParamRigWristR", "ParamRigWristL", "ParamRigWaveDepth",
    "ParamRigWaveOpen", "ParamHandShapeR", "ParamRigPointFoldR",
    "ParamRigPalmTurnR", "ParamRigBowTorso", "ParamRigBowHead",
    "ParamRigWeightShift", "ParamEyeBallY", "ParamRigArtVisible",
}
# A breath/face tracking input can return to VTube Studio's own value.
# Compare the authored drawing pose and the authored eye/mouth ranges.
REST = {key for key in TRACK if key.startswith("ParamRig") or key=="ParamHandShapeR"}


def write(path, contents):
    path.write_text(json.dumps(contents, ensure_ascii=False, indent=2)+"\n")


def prepare(src, voice, dst):
    adoption = Path(__file__).resolve().parents[4] / "verification/v38-adoption.json"
    assert sha256(voice.read_bytes()).hexdigest() == json.loads(adoption.read_text())["wave_sha256"]
    shutil.copytree(src, dst)
    shutil.copy2(voice, dst/"adopted-i.wav")
    config = dst/(VERSION+".vtube.json")
    settings = json.loads(config.read_text())
    settings["Name"] = REVIEW
    settings["ModelID"] = uuid5(NAMESPACE_URL, REVIEW).hex
    settings["SavedActiveExpressions"] = []
    for hotkey in settings["Hotkeys"]:
        name = hotkey.get("File","").removesuffix(".motion3.json")
        if name not in ORDER:
            continue
        hotkey["HotkeyID"] = uuid5(NAMESPACE_URL, f"{REVIEW}/{name}").hex
        hotkey["Name"] = f"検証 {name}"
        hotkey["Triggers"] = {"Trigger1":"","Trigger2":"","ScreenButton":-1}
        if name not in VOICED:
            continue
        slot = {"Slot":0,"Reverse":False,
                "Volume":{"Min":80,"Max":80},"Delay":{"Min":0,"Max":0},
                "Pitch":{"Min":1,"Max":1},"Pan":{"Min":0,"Max":0},
                "Sounds":[{"FileName":"adopted-i.wav","Volume":1,"Pitch":1}],
                "ModifierVolumeByDistanceOn":False,"ModifierPanByPositionOn":False}
        hotkey["SoundConfig"] = {"SoundActive":True,"StopWhenInactive":False,
                                 "StopFadeOutSeconds":0,"SoundSlots":[slot]}
    write(config, settings)


def record(token, capture, runtime, output, log, only):
    selected = tuple(only or ORDER)
    durations = {name:json.loads((runtime/"motions"/f"{name}.motion3.json").read_text())["Meta"]["Duration"]
                 for name in selected}
    head = 1.05
    gap = .76
    capture_duration = head+sum(durations.values())+gap*len(selected)+2.0
    frame = {"timeInSeconds":0,"valuesAreRelativeToModel":False,
             "positionX":.10,"positionY":.25,"rotation":0,"size":-94}
    with Client() as client:
        auth = client.rpc("Authentication", dict(PLUGIN,authenticationToken=token.read_text().strip()))
        if not auth["authenticated"]:
            raise RuntimeError("Existing VTube Studio API authorization is unavailable")
        before = client.rpc("CurrentModel")
        model_list = client.rpc("AvailableModels")["availableModels"]
        model = next((m for m in model_list if m["modelName"]==REVIEW),None)
        if not model:
            raise RuntimeError("The v20 check copy is missing from the VTube Studio model list")
        if before.get("modelID") != model["modelID"]:
            load_model(client,model["modelID"])
        try:
            for attempt in range(40):
                state = client.rpc("CurrentModel")
                if state.get("modelID")==model["modelID"]:
                    break
                time.sleep(.15)
            assert state.get("modelID")==model["modelID"]
            client.rpc("MoveModel", frame)
            time.sleep(.45)
            keys = {h["name"]:h["hotkeyID"] for h in client.rpc("HotkeysInCurrentModel")["availableHotkeys"]}
            assert all("検証 "+name in keys for name in selected)

            def get_sample(origin):
                started = time.monotonic()
                reply = client.rpc("Live2DParameterList")
                finished = time.monotonic()
                if "modelID" in reply:
                    assert reply["modelID"]==model["modelID"],reply["modelName"]
                else:
                    assert reply["modelName"] in (REVIEW,VERSION),repr(reply["modelName"])
                parameters = {p["name"]:p["value"] for p in reply["parameters"] if p["name"] in TRACK}
                assert TRACK.issubset(parameters)
                return {"t":(started+finished)*.5-origin,"rttMs":(finished-started)*1000,"v":parameters}

            baseline=get_sample(time.monotonic())["v"]
            report={"model":VERSION,"appVersion":client.rpc("APIState")["vTubeStudioVersion"],
                    "capture":"ScreenCaptureKit window and shared app audio","voiced":[n for n in selected if n in VOICED],
                    "authoredMotionFilesChangedForCapture":False,"baseline":baseline,"runs":[]}
            with subprocess.Popen([str(capture),str(output),str(capture_duration)],
                                  stdout=subprocess.PIPE,text=True) as writer:
                if writer.stdout.readline().strip()!="recording":
                    raise RuntimeError("ScreenCaptureKit could not start recording")
                ready=time.monotonic()
                time.sleep(head)
                for name in selected:
                    started=time.monotonic()
                    client.rpc("HotkeyTrigger",{"hotkeyID":keys["検証 "+name]})
                    acknowledged=time.monotonic()
                    samples=[]
                    while time.monotonic()-started<durations[name]+gap:
                        samples.append(get_sample(ready))
                        time.sleep(.012)
                    settled=samples[-1]["v"]
                    report["runs"].append({"motion":name,"durationSec":durations[name],
                        "triggerSecAfterCaptureReady":started-ready,"triggerRttMs":(acknowledged-started)*1000,
                        "samples":samples,"maxRestDifferenceAfterMotion":
                            max(abs(settled[k]-baseline[k]) for k in REST)})
                    write(log,report)
                    print(name,"samples",len(samples),"settled",
                          round(report["runs"][-1]["maxRestDifferenceAfterMotion"],4),flush=True)
                if writer.wait():
                    raise RuntimeError("ScreenCaptureKit did not save the recording")
        finally:
            previous=before.get("modelID")
            if previous and previous!=model["modelID"]:
                load_model(client,previous)


def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="command",required=True)
    staging=sub.add_parser("prepare")
    for arg in ("src","voice","dst"):
        staging.add_argument(arg,type=Path)
    playback=sub.add_parser("record")
    for arg in ("token","capture","runtime","output","log"):
        playback.add_argument(arg,type=Path)
    playback.add_argument("--only",nargs="+",choices=ORDER)
    args=vars(parser.parse_args())
    command=args.pop("command")
    {"prepare":prepare,"record":record}[command](**args)


if __name__=="__main__":
    main()
