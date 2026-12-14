"""Record Mac VTube Studio inputs and outputs around each v18 motion."""
import argparse
from contextlib import closing
import json
import time
import uuid
from pathlib import Path

MOTIONS=(("wave",2.70,"Relieved"),("explain",2.80,"Think"),
         ("bow",2.6666667,"Smile"),("shift",3.40,"Concern"))
TRACKING=("FaceAngleX","FaceAngleY","FaceAngleZ","EyeOpenLeft","EyeOpenRight",
          "EyeRightX","EyeRightY","MouthOpen","MouthSmile","VoiceVolume",
          "VoiceVolumePlusMouthOpen","BrowLeftY","BrowRightY")
RIG=("ParamNagiTrackingFrame","ParamAngleX","ParamAngleY","ParamAngleZ",
     "ParamEyeLOpen","ParamEyeROpen","ParamEyeBallX","ParamEyeBallY",
     "ParamMouthOpenY","ParamMouthForm","ParamMouthSmile","ParamBrowLY","ParamBrowRY")
IDENTITY={"pluginName":"Nagi v18 local QA","pluginDeveloper":"Nagi model development"}
NAME="nagi-fullbody-new-art-v3-tracking-v18"


def caller(socket):
    def request(kind,data=None):
        request_id=uuid.uuid4().hex
        socket.send(json.dumps({"apiName":"VTubeStudioPublicAPI","apiVersion":"1.0",
                                "requestID":request_id,"messageType":kind+"Request","data":data or {}}))
        while True:
            reply=json.loads(socket.recv())
            if reply.get("requestID")!=request_id:
                continue
            if reply.get("messageType")!=kind+"Response":
                raise RuntimeError(f"{kind}: {reply.get('data')}")
            return reply["data"]
    return request


def select(items,names):
    values={item["name"]:item["value"] for item in items}
    return {name:values.get(name) for name in names}


def session(call,stage,count,runner,id_expected):
    records=[]
    start=time.perf_counter()
    for _ in range(count):
        raw=call("InputParameterList")
        model=call("Live2DParameterList")
        if model.get("modelID")!=id_expected:
            raise RuntimeError("Active model changed during this run.")
        records.append({"elapsed_sec":round(time.perf_counter()-runner,4),
                        "phase":stage,"tracking_inputs":select(raw["defaultParameters"],TRACKING),
                        "model_outputs":select(model["parameters"],RIG)})
        # The lists can be large. Sample them at 8 Hz.
        time.sleep(max(0,start+len(records)/8-time.perf_counter()))
    return records


def record(args):
    from websocket import create_connection
    output=args.output
    if output.exists():
        raise FileExistsError(output)
    config=json.loads(args.config.read_text(encoding="utf8"))
    expected=config["ModelID"]
    with closing(create_connection("ws://127.0.0.1:8001",timeout=60,http_no_proxy=["127.0.0.1"])) as ws:
        api=caller(ws)
        state=api("APIState")
        token=api("AuthenticationToken",IDENTITY)["authenticationToken"]
        if not api("Authentication",IDENTITY|{"authenticationToken":token})["authenticated"]:
            raise RuntimeError("VTube Studio API access was not granted.")
        ws.settimeout(8)
        current=api("CurrentModel")
        if current.get("modelID")!=expected:
            raise RuntimeError(f"Load test model {NAME} before recording.")
        keys={item["file"].replace("\\","/").split("/")[-1]:item["hotkeyID"]
              for item in api("HotkeysInCurrentModel")["availableHotkeys"] if item.get("file")}
        running=[]
        for gesture,duration,expression in MOTIONS:
            input(f"{gesture} / {expression}: enable only this expression, start watching the scene, press Enter. ")
            start=time.perf_counter()
            ordinary=session(api,"ordinary",8,start,expected)
            triggered=time.perf_counter()-start
            api("HotkeyTrigger",{"hotkeyID":keys[f"{gesture}.motion3.json"]})
            moving=session(api,"playback",round(duration*8),start,expected)
            ends=session(api,"post",10,start,expected)
            visual=input("Record feet, clothes/hair, expression, and idle return as seen on screen: ")
            running.append({"gesture":gesture,"expression":expression,"trigger_at_sec":triggered,
                            "visual_observation":visual,"samples":ordinary+moving+ends})
            packet={"model_id":expected,"model":NAME,"vts_version":state.get("vTubeStudioVersion"),
                    "input_mode_operator_selected":args.mode,"tests":running}
            output.write_text(json.dumps(packet,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path,help="The installed v18 .vtube.json")
    p.add_argument("output",type=Path,help="A new local json log")
    p.add_argument("--mode",choices=("camera","microphone","camera+microphone"),required=True)
    record(p.parse_args())
