"""Replay the packaged motion through VTube Studio's localhost Public API."""
from contextlib import closing
import argparse
import csv
import itertools
import json
from pathlib import Path
import time

from websocket import create_connection

HERE=Path(__file__).resolve().parents[1]
NAME="sumire-independent-fullbody-v1"
IDENTITY={"pluginName":"Sumire v11 Verification","pluginDeveloper":"Komairo Hiyori"}
IDS=("ParamSumireGesture","ParamAngleX","ParamSumireWave","ParamMouthOpenY","ParamEyeLOpen","ParamEyeROpen")
COUNTER=itertools.count()

def ask(ws,action,**data):
    id=str(next(COUNTER))
    ws.send(json.dumps(dict(apiName="VTubeStudioPublicAPI",apiVersion="1.0",requestID=id,
                           messageType=action+"Request",data=data)))
    while True:
        packet=json.loads(ws.recv())
        if packet.get("requestID")!=id:
            continue
        if packet["messageType"]=="APIError":
            raise RuntimeError(action+": "+packet["data"]["message"])
        return packet["data"]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tag",choices=("full-showcase","contour-showcase"),default="full-showcase")
    args=parser.parse_args()
    with closing(create_connection("ws://127.0.0.1:8001",timeout=120)) as ws:
        api=ask(ws,"APIState")
        token=ask(ws,"AuthenticationToken",**IDENTITY)["authenticationToken"]
        assert ask(ws,"Authentication",**IDENTITY,authenticationToken=token)["authenticated"]
        ws.settimeout(7)
        previous=ask(ws,"CurrentModel")
        print("Connected to VTube Studio",flush=True)
        models=ask(ws,"AvailableModels")["availableModels"]
        target=next(m["modelID"] for m in models if m["modelName"]==NAME)
        try:
            ask(ws,"ModelLoad",modelID=target)
            for _ in range(48):
                model=ask(ws,"CurrentModel")
                if model.get("live2DModelName")==NAME+".model3.json":
                    break
                time.sleep(.25)
            else:
                raise RuntimeError("New model did not load")
            time.sleep(.6)
            key=next(k["hotkeyID"] for k in ask(ws,"HotkeysInCurrentModel")["availableHotkeys"] if k["name"]=="FullShowcase")
            ask(ws,"HotkeyTrigger",hotkeyID=key)
            print("FullShowcase playing",flush=True)
            start=time.monotonic()
            rows=[]
            while (elapsed:=time.monotonic()-start)<28.0:
                values={p["name"]:p["value"] for p in ask(ws,"Live2DParameterList")["parameters"]}
                rows.append([round(elapsed,4),*(round(values[k],6) for k in IDS)])
                time.sleep(.095)
            ranges=json.loads((HERE/"verification/gesture-ranges.json").read_text(encoding="utf-8"))
            limits=[(ranges[name]["start"],ranges[name]["end"]) for name in ("wave","palm","bow","weight")]
            counts=[len({round(r[1]) for r in rows if lo<r[1]<hi}) for lo,hi in limits]
            angles=[r[2] for r in rows]
            tail=[r for r in rows if r[0]>=26.7]
            assert all(n>=8 for n in counts),counts
            assert min(angles)<-24 and max(angles)>24,(min(angles),max(angles))
            assert all(max(abs(x) for x in r[1:5])<.05 for r in tail) and len(tail)>5
            out=HERE/"verification"
            with (out/f"vts-{args.tag}.csv").open("w",encoding="utf-8",newline="") as dest:
                writer=csv.writer(dest,lineterminator="\n")
                writer.writerow(("seconds",*IDS))
                writer.writerows(rows)
            result=dict(version=api["vTubeStudioVersion"],platform="Windows Steam",model=NAME,
                        texture_count=model["numberOfTextures"],motion="FullShowcase",samples=len(rows),
                        distinct_art_states_wave_palm_bow_weight=counts,
                        measured_angle=[min(angles),max(angles)],neutral_tail_samples=len(tail))
            (out/f"vts-{args.tag}.json").write_text(json.dumps(result,indent=2)+"\n")
            print(result,flush=True)
        finally:
            if previous.get("modelLoaded") and previous.get("modelID")!=target:
                ask(ws,"ModelLoad",modelID=previous["modelID"])

if __name__=="__main__":
    main()
