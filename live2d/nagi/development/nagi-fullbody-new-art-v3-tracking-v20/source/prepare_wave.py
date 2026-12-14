"""Align the raised right forearm to wave-03 without modifying the motion keys."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.with_name(ROOT.name.removesuffix("20") + "18") / "source"))
from package_production import inputs

SCALE = 0.9375
CANVAS = (640, 646)
X, Y = np.meshgrid(np.arange(CANVAS[0], dtype="float32"), np.arange(CANVAS[1], dtype="float32"))
SCREEN_X, SCREEN_Y = X * SCALE + 20, Y * SCALE


def ease(value):
    u = np.clip(value, 0, 1)
    return u*u*(3-2*u)


def align(cel, weight):
    # Keep the outside of the arm moving together, blend toward the original
    # elbow and shoulder, and leave the head, torso and lower body anchored.
    region = ease((290-SCREEN_X)/58) * ease((SCREEN_Y-138)/32) * ease((354-SCREEN_Y)/96)
    dx = weight * region * 10 / SCALE
    dy = weight * region * (-3 + .052*(SCREEN_Y-217)) / SCALE
    source = np.asarray(cel, dtype="float32") / 255
    source[:, :, :3] *= source[:, :, 3:]
    warped = cv2.remap(source, X-dx, Y-dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    np.divide(warped[:, :, :3], warped[:, :, 3:], out=warped[:, :, :3], where=warped[:, :, 3:] > 0)
    return Image.fromarray(np.rint(np.clip(warped,0,1)*255).astype("uint8"), "RGBA")


def main(v19, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(v19):
        copyfile(v19 / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v19", "tracking-v20")
                    .replace("追従 v19", "追従 v20"), encoding="utf8")
    path = work / "sprites.csv"
    with path.open(newline="",encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    changed = []
    for row in rows:
        name, x, y, order, *ids = row
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(ids[0])
        weight = float(ease((pose-37)/5)*ease((47-pose)/5))
        if weight == 0:
            continue
        canvas = Image.new("RGBA", CANVAS)
        with Image.open(v19 / f"{name}.png") as image:
            canvas.paste(image.convert("RGBA"), (int(x),int(y)))
        updated = align(canvas,weight)
        box = updated.getbbox()
        updated.crop(box).save(work/f"{name}.png",optimize=True)
        row[1:3] = map(str,box[:2])
        changed.append(pose)
    if changed != list(range(38,47)):
        raise ValueError(f"Unexpected source cels: {changed}")
    with path.open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v19",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.v19,args.work)
