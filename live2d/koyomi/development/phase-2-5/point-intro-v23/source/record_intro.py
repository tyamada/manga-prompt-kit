"""Replay exactly the same audio and motion timeline against two VTube Studio models."""
import argparse
import json
from pathlib import Path
from threading import Event
from types import SimpleNamespace

from intro_hotkey import authenticate, present, restore_session
from replay_audio_clock import load_motion, snapshot
from run_probe import CAMERA, wait_model
from vts_client import Client, PLUGIN, load_model


def record(models, voice, player, output):
    output.mkdir()
    with Client() as client:
        client.socket.settimeout(360)
        print("Authorizing VTube Studio", flush=True)
        token = client.rpc("AuthenticationToken", PLUGIN)["authenticationToken"]
        authenticate(client, token)
        print("Authorized", flush=True)
        original = client.rpc("CurrentModel")
        available = {model["modelName"]: model["modelID"]
                     for model in client.rpc("AvailableModels")["availableModels"]}
        for label, path in zip(("before","after"), models, strict=True):
            directory = output/label/"take-1"
            directory.mkdir(parents=True)
            model = available[path.name]
            duration, curves = load_motion(path)
            definitions = json.loads((path/"replay-inputs.json").read_text())
            created = []
            try:
                existing = {p["name"] for p in client.rpc("InputParameterList")["customParameters"]}
                for definition in definitions:
                    name = definition["parameterName"]
                    if name in existing:
                        raise RuntimeError(f"Temporary input {name} already exists")
                    client.rpc("ParameterCreation", definition)
                    created.append(name)
                load_model(client, model)
                wait_model(client, model)
                client.rpc("MoveModel", CAMERA)
                lead, preroll = .088, .55
                _, report, events = present(client, player, voice, directory, duration, curves, definitions,
                                             lead, preroll, SimpleNamespace(abort=Event()))
                if client.rpc("CurrentModel")["modelID"] != model:
                    raise RuntimeError("The selected model changed during recording")
                ending = snapshot(client, curves, duration)
                for name in ("ParamMouthOpenY", "ParamRigPointArtwork", "ParamRigWaveReturnArtwork", "ParamRigFistArtwork"):
                    if abs(ending[name][1]) > .015:
                        raise RuntimeError(f"{name} did not return to idle")
                data = {"leadMs":lead*1000, "prerollSec":preroll, "triggeredByAPI":True,
                        "hotkeyToScheduledAudioMs":None, "suppressedDuplicateEvents":0,
                        "endPose":ending, "capture":report, "events":events, "camera":CAMERA}
                (directory/"replay.json").write_text(json.dumps(data,indent=2)+"\n")
                print(label, report, flush=True)
            finally:
                restore_session(client, original, model, created)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("before","after","voice","player","output"):
        p.add_argument(name,type=Path)
    a = p.parse_args()
    record((a.before,a.after),a.voice,a.player,a.output)
