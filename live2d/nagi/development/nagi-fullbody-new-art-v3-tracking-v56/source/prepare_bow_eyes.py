"""Add an animation-controlled eye closure without changing eye tracking inputs."""
import argparse
import json
from pathlib import Path
from shutil import copyfile
import sys

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs

PARAMETER = "ParamNagiBowEyeClose"
ONSET = 28 / 30
CLOSED = 37 / 30
RISE = 47 / 30
OPEN = 58 / 30


def replace(source, old, new, count=1):
    if source.count(old) != count:
        raise ValueError(f"Expected {count} occurrences of {old!r}")
    return source.replace(old, new)


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    source = java.read_text(encoding="utf-8").replace("tracking-v55", "tracking-v56")
    source = replace(source, "追従 v55", "追従 v56")
    source = replace(source, "BuildNagi.Key angle,BuildNagi.Key surprise) throws Exception {",
                     "BuildNagi.Key angle,BuildNagi.Key surprise,BuildNagi.Key bowClose) throws Exception {")
    source = replace(source, "float openness=v.get(0),happy=v.get(1),turn=v.get(2)/16f;",
                     "float openness=v.get(0)*(1-v.get(4)),happy=v.get(1);")
    source = replace(source, "var shape=List.of(open,smile,angle,surprise);",
                     "var shape=List.of(open,smile,angle,surprise,bowClose);")
    source = replace(source, "fade((v.get(0)-.06f)/.28f)",
                     "fade((v.get(0)*(1-v.get(4))-.06f)/.28f)")
    source = replace(source, "return 1-fade(v.get(0)/.22f);",
                     "return 1-fade(v.get(0)*(1-v.get(4))/.22f);")
    source = replace(source, "featureForms(iris,List.of(gx,gy,open),",
                     "featureForms(iris,List.of(gx,gy,open,bowClose),")
    source = replace(source, "return fade(v.get(2)/.19f);",
                     "return fade(v.get(2)*(1-v.get(3))/.19f);")
    marker = 'eye("R",places[0],eyeR,eyeSmileR,gazeX,gazeY,affectEye,surprise);'
    source = replace(source, marker,
                     f'var bowClose=withValues(BuildNagi.parameter(model,"{PARAMETER}",'
                     '"お礼の閉眼",0,1,0),0,.72f,1);\n'
                     '        eye("R",places[0],eyeR,eyeSmileR,gazeX,gazeY,affectEye,surprise,bowClose);')
    source = replace(source, 'eye("L",places[1],eyeL,eyeSmileL,gazeX,gazeY,affectEye,surprise);',
                     'eye("L",places[1],eyeL,eyeSmileL,gazeX,gazeY,affectEye,surprise,bowClose);')
    java.write_text(source, encoding="utf-8")


def ease_segment(start, end, low, high):
    width = (end - start) / 3
    return [1, start + width, low, end - width, high, end, high]


def apply_motion(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = data["Meta"]
    if any(curve["Id"] == PARAMETER for curve in data["Curves"]):
        raise ValueError("The bow motion already contains its eye curve")
    data["Curves"].append({
        "Target": "Parameter", "Id": PARAMETER,
        "Segments": [0, 0, 0, ONSET, 0, *ease_segment(ONSET, CLOSED, 0, 1),
                     0, RISE, 1, *ease_segment(RISE, OPEN, 1, 0), 0, meta["Duration"], 0],
    })
    meta["CurveCount"] += 1
    meta["TotalSegmentCount"] += 5
    meta["TotalPointCount"] += 10
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
