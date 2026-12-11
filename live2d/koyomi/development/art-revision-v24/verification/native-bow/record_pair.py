"""Record the two standalone bow motions from the local VTube Studio window."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from uuid import NAMESPACE_URL, uuid5

DEVELOPMENT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(DEVELOPMENT/"art-revision-v5/source"))
from vts_tracking import Client, PLUGIN, load_model

VERSIONS=(23,24)
FRAME={"timeInSeconds":0,"valuesAreRelativeToModel":False,"positionX":.10,
       "positionY":.25,"rotation":0,"size":-94}
CONTROLS={"ParamRigBowTorso","ParamRigBowHead","ParamEyeBallY",
          *(f"ParamRig{joint}{side}" for joint in ("Shoulder","Elbow","Wrist") for side in "RL"),
          "ParamEyeROpen","ParamEyeLOpen"}
HOTKEY="おじぎ・実機比較"

def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n")


def version_name(version):
    return f"koyomi-art-revision-v{version}"


def review_name(version):
    return f"{version_name(version)}-native-bow-v24"


def stage(destination):
    destination.mkdir(exist_ok=True,parents=True)
    for version in VERSIONS:
        name=version_name(version)
        src=DEVELOPMENT/f"art-revision-v{version}"/"runtime"/name
        target=destination/review_name(version)
        shutil.copytree(src,target)
        config=target/(name+".vtube.json")
        settings=json.loads(config.read_text())
        settings["Name"]=review_name(version)
        settings["ModelID"]=uuid5(NAMESPACE_URL,review_name(version)).hex
        settings["SavedActiveExpressions"]=[]
        hotkey=next(k for k in settings["Hotkeys"] if k["File"]=="gesture-thanks.motion3.json")
        hotkey.update(Name=HOTKEY,HotkeyID=uuid5(NAMESPACE_URL,review_name(version)+"/gesture-thanks").hex,
                      Triggers={"Trigger1":"","Trigger2":"","ScreenButton":-1})
        save(config,settings)
        assert (src/"motions/gesture-thanks.motion3.json").read_bytes()==(target/"motions/gesture-thanks.motion3.json").read_bytes()


def record(token,capture,staged,output):
    with Client() as client:
        result=client.rpc("Authentication",dict(PLUGIN,authenticationToken=token.read_text().strip()))
        assert result["authenticated"]
        previous=client.rpc("CurrentModel")
        loaded=client.rpc("AvailableModels")["availableModels"]
        report={"vTubeStudioVersion":client.rpc("APIState")["vTubeStudioVersion"],
                "frame":FRAME,"captures":[]}
        try:
            for version in VERSIONS:
                target=next(m for m in loaded if m["modelName"]==review_name(version))
                if client.rpc("CurrentModel").get("modelID")!=target["modelID"]:
                    load_model(client,target["modelID"])
                for _ in range(30):
                    state=client.rpc("CurrentModel")
                    if state.get("modelID")==target["modelID"]: break
                    time.sleep(.15)
                assert state.get("modelID")==target["modelID"]
                client.rpc("MoveModel",FRAME)
                time.sleep(.55)
                hotkey=next(h for h in client.rpc("HotkeysInCurrentModel")["availableHotkeys"]
                            if h["name"]==HOTKEY)
                movie=output/f"bow-v{version}-raw.mp4"
                source=staged/review_name(version)/"motions/gesture-thanks.motion3.json"
                values={"version":version,"bowSha256":sha256(source.read_bytes()).hexdigest(),"samples":[]}
                with subprocess.Popen([str(capture),str(movie),"5.5"],
                                      stdout=subprocess.PIPE,text=True) as process:
                    if process.stdout.readline().strip()!="recording":
                        raise RuntimeError("ScreenCaptureKit did not start")
                    ready=time.monotonic()
                    def sample():
                        request=time.monotonic()
                        reply=client.rpc("Live2DParameterList")
                        t=(request+time.monotonic())/2-ready
                        assert reply.get("modelID")==target["modelID"] or reply.get("modelName") in (
                            version_name(version),review_name(version))
                        data={p["name"]:p["value"] for p in reply["parameters"] if p["name"] in CONTROLS}
                        assert CONTROLS <= data.keys()
                        values["samples"].append({"timeSecAfterReady":t,"parameters":data})
                    while time.monotonic()-ready<1.05:
                        sample()
                        time.sleep(.012)
                    started=time.monotonic()
                    client.rpc("HotkeyTrigger",{"hotkeyID":hotkey["hotkeyID"]})
                    values["triggerSecAfterReady"]=started-ready
                    while time.monotonic()-started<3.12:
                        sample()
                        time.sleep(.011)
                    assert process.wait()==0
                first,last=(values["samples"][i]["parameters"] for i in (0,-1))
                for key in CONTROLS:
                    assert abs(first[key]-last[key])<.01,(version,key,first[key],last[key])
                assert max(sample["parameters"]["ParamRigBowTorso"] for sample in values["samples"]) > .9
                values["captureWindowSha256"]=sha256(movie.read_bytes()).hexdigest()
                report["captures"].append(values)
                save(output/"api-log.json",report)
                print(f"v{version}: {len(values['samples'])} samples, returned to idle",flush=True)
        finally:
            if previous.get("modelID") and client.rpc("CurrentModel").get("modelID")!=previous["modelID"]:
                load_model(client,previous["modelID"])


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    modes=cli.add_subparsers(dest="mode",required=True)
    modes.add_parser("stage").add_argument("destination",type=Path)
    runner=modes.add_parser("record")
    for arg in ("token","capture","staged","output"):
        runner.add_argument(arg,type=Path)
    args=vars(cli.parse_args())
    mode=args.pop("mode")
    {"stage":stage,"record":record}[mode](**args)
