"""Exercise the four new motions through an authorized local VTube Studio API."""
import argparse
from contextlib import closing
import json
import math
from pathlib import Path
import time

from websocket import create_connection
from package_runtime import NAME, MOTIONS, POSE

PARAMETERS = (POSE, "ParamAngleX", "ParamAngleY", "ParamAngleZ", "ParamEyeLOpen",
              "ParamEyeROpen", "ParamEyeBallX", "ParamEyeBallY", "ParamMouthOpenY",
              "ParamMouthForm", "ParamBrowLY", "ParamBrowRY", "ParamBreath")


def verify(output):
    with closing(create_connection("ws://127.0.0.1:8001",timeout=60,http_no_proxy=["127.0.0.1"])) as socket:
        request = 0
        def call(kind,data=None):
            nonlocal request
            request += 1
            ident = str(request)
            socket.send(json.dumps(dict(apiName="VTubeStudioPublicAPI",apiVersion="1.0",requestID=ident,
                                        messageType=kind+"Request",data=data or {})))
            while True:
                reply = json.loads(socket.recv())
                if reply.get("requestID") == ident:
                    if reply["messageType"] != kind+"Response":
                        raise RuntimeError(f"{kind}: {reply['data'].get('errorID')} {reply['data'].get('message')}")
                    return reply["data"]
        state = call("APIState")
        identity = {"pluginName":"Nagi v29 Tracking Test","pluginDeveloper":"Nagi Local QA"}
        token = call("AuthenticationToken",identity)["authenticationToken"]
        if not call("Authentication",{**identity,"authenticationToken":token})["authenticated"]:
            raise RuntimeError("API authentication did not complete")
        socket.settimeout(8)
        model = next(model for model in call("AvailableModels")["availableModels"]
                     if model.get("modelName") == "瀬尾凪 新規全身原画 v1"
                     or str(model.get("modelLoadPath","")).split("/")[-1].startswith(NAME))
        mid = model["modelID"]
        prior = call("CurrentModel")["modelID"]
        def load(mid):
            if mid != call("CurrentModel")["modelID"]:
                call("ModelLoad",{"modelID":mid})
            for _ in range(60):
                if call("CurrentModel")["modelID"] == mid:
                    return
                time.sleep(.15)
            raise RuntimeError("VTube Studio did not load the requested model")
        try:
            load(mid)
            keys = {k["file"]:k["hotkeyID"] for k in call("HotkeysInCurrentModel")["availableHotkeys"]}
            checks = {}
            for gesture,(_,points) in MOTIONS.items():
                call("HotkeyTrigger",{"hotkeyID":keys[gesture+".motion3.json"]})
                start = time.perf_counter()
                samples = []
                while (t:=time.perf_counter()-start) < points[-1][0]+.75:
                    input_values = dict(FaceAngleX=24*math.sin(2.8*t),FaceAngleY=8*math.sin(3.0*t),
                        FaceAngleZ=10*math.sin(2.2*t),EyeOpenLeft=min(1,max(0,abs(t-.65)-.13)*9),
                        EyeOpenRight=min(1,max(0,abs(t-1.50)-.13)*9),EyeRightX=.55*math.sin(2*t),
                        EyeRightY=.34*math.sin(4*t),MouthOpen=max(0,.84*math.sin(9*t)),
                        MouthSmile=.54+.37*math.sin(4*t),BrowLeftY=.55+.4*math.sin(3*t),
                        BrowRightY=.55+.4*math.sin(4*t))
                    call("InjectParameterData",dict(faceFound=True,mode="set",
                        parameterValues=[dict(id=k,value=v) for k,v in input_values.items()]))
                    measured = call("Live2DParameterList")
                    if measured["modelID"] != mid:
                        raise RuntimeError("Active model changed during verification")
                    values = {p["name"]:p["value"] for p in measured["parameters"]}
                    samples.append({"seconds":round(t,3),**{p:round(values[p],4) for p in PARAMETERS}})
                    time.sleep(.020)
                ranges = {p:[min(x[p] for x in samples),max(x[p] for x in samples)] for p in PARAMETERS}
                if ranges[POSE][1] < max(p for _,p in points)-.3 or abs(samples[-1][POSE]) > .001:
                    raise RuntimeError(f"{gesture}: did not pass through key poses and return to idle")
                checks[gesture] = {"range":ranges,"end":samples[-1],"samples":samples}
                output.write_text(json.dumps({
                    "version":state["vTubeStudioVersion"],"platform":"Windows",
                    "input":"simulated VTube Studio API input, no physical camera or microphone",
                    "model":NAME,"tests":checks,
                },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        finally:
            if prior and prior != mid:
                load(prior)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    verify(parser.parse_args().output)
