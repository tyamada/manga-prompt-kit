"""Match the horizontal turn to the four chest-up illustrations."""
import argparse
import copy
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

from prepare_v86 import FPS, OLD, previous, read, baseline_data, ease
sys.path.insert(0, str(OLD/"source"))
from preview_motions import sample_turn


def face_cost(ref, image):
    # Limit the fit to the face and bangs; collar and hair ends remain fixed.
    area = np.s_[90:180,265:382]
    a, b = [cv2.GaussianBlur(cv2.cvtColor(rgb[area], cv2.COLOR_RGB2GRAY), (0,0), 1.35)
            for rgb in (ref, image)]
    return float(np.mean(abs(a.astype(np.float32)-b)))


def write_turn(work, classes, cubism):
    cv2.setNumThreads(2)
    original = read(OLD/"runtime/motions/TurnCheck.motion3.json")
    curve = original["Curves"][0]
    keys = [key for key in baseline_data()[0] if key["key"] == "turncheck"]
    frames = [key["frame"] for key in keys]
    duration = original["Meta"]["Duration"]
    offsets = np.linspace(-3, 3, 9)
    base_angles = [sample_turn(curve, index/FPS) for index in frames]
    rows = [previous.row(ParamAngleX=base+dx) for base in base_angles for dx in offsets]
    samples = previous.preview_runtime.render(OLD/"runtime", rows, work, classes, cubism, "turn-v86-fit")
    weights, report = [], []
    for j, (frame, base) in enumerate(zip(frames, base_angles, strict=True)):
        ref = np.asarray(Image.open(work/f"turncheck-{frame:03}-registered.png").convert("RGB"))
        candidate = samples[j*len(offsets):(j+1)*len(offsets)]
        costs = [face_cost(ref, image) for image in candidate]
        # Keep the move close to the existing motion if adjacent angles fit alike.
        best = int(np.argmin(np.asarray(costs)+.035*offsets**2))
        weights.append(float(offsets[best]))
        report.append({"frame":frame, "v85_angle":round(base,4), "v86_angle":round(base+offsets[best],4),
                       "score_v85":round(costs[4],4), "score_v86":round(costs[best],4)})
    last = round(duration*FPS)
    values = []
    for i in range(last+1):
        delta = sum(offset*float(ease(1-abs(i-f)/13)) for f,offset in zip(frames,weights,strict=True))
        values.append(sample_turn(curve,i/FPS)+delta)
    result = copy.deepcopy(original)
    result["Meta"].update({"AreBeziersRestricted":True,"TotalSegmentCount":last,"TotalPointCount":last+1})
    result["Curves"][0]["Segments"] = [0,round(values[0],6)]
    for i, value in enumerate(values[1:], 1):
        result["Curves"][0]["Segments"].extend((0,i/FPS,round(value,6)))
    (work/"TurnCheck.motion3.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    (work/"turn-fit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work","classes","cubism"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    write_turn(args.work,args.classes,args.cubism)
