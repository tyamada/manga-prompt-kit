"""Match the greeting sleeve folds and outer back hair to the approved wave-03 drawing."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.with_name(ROOT.name.removesuffix("21") + "18") / "source"))
from package_production import inputs

SCALE = 0.9375
SIZE = (640, 646)
X, Y = np.meshgrid(np.arange(SIZE[0], dtype="float32"), np.arange(SIZE[1], dtype="float32"))
SX, SY = X * SCALE + 20, Y * SCALE


def smooth(value):
    t = np.clip(value, 0, 1)
    return t*t*(3-2*t)


def warped_hair(rgba, strength):
    # Join the detached lock to the neighboring hair below the raised elbow.
    # Leave the sleeve hem, torso and hemline outside the support.
    vertical = smooth((SY-338)/24) * smooth((423-SY)/17)
    horizontal = smooth((262-SX)/53)
    dx = 21 * vertical * horizontal * strength / SCALE
    premultiplied = rgba.copy()
    premultiplied[:, :, :3] *= premultiplied[:, :, 3:]
    out = cv2.remap(premultiplied, X-dx, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    np.divide(out[:, :, :3], out[:, :, 3:], out=out[:, :, :3], where=out[:, :, 3:] > 0)
    return out


def sleeve_folds(rgba, artwork, shift, strength):
    # Match only the cloth inside the sleeve. Keep the established hand and
    # cuff silhouette, and blend out before the cloth meets hair or torso.
    donor = cv2.remap(artwork, X-shift, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    x_left = np.interp(SY, [261,278,308,330,340], [201,200,203,210,218])
    x_right = np.interp(SY, [261,278,308,330,340], [229,233,241,247,244])
    mask = smooth((SX-x_left-2)/9) * smooth((x_right-SX)/8)
    mask *= smooth((SY-264)/13) * smooth((343-SY)/13)
    mask *= smooth((donor[:,:,3]-.78)/.2)*smooth((rgba[:,:,3]-.78)/.2)
    mask *= smooth((donor[:,:,0]-.37)/.17)*smooth((rgba[:,:,0]-.38)/.15)
    blend = (.86*strength*mask)[:, :, None]
    rgba[:, :, :3] += (donor[:, :, :3]-rgba[:, :, :3])*blend
    return rgba


def main(previous, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(previous):
        copyfile(previous / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v20", "tracking-v21")
                    .replace("追従 v20", "追従 v21"), encoding="utf8")
    path = work / "sprites.csv"
    with path.open(newline="",encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    artwork_path = ROOT.parent / "nagi-fullbody-new-art-v3/art/wave-03.png"
    with Image.open(artwork_path) as original:
        donor = np.array(original.convert("RGBA").crop((0,0,*SIZE)),dtype="float32")/255
    changed = []
    # The clips near the fully raised pose have virtually the same cuff
    # height. The art correction recedes before the return is under way.
    for row in rows:
        name, x, y, _, *ids = row
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(ids[0])
        strength = float(smooth((pose-37)/5)*smooth((48-pose)/5))
        if strength == 0:
            continue
        canvas = Image.new("RGBA",SIZE)
        with Image.open(previous / f"{name}.png") as source:
            canvas.paste(source.convert("RGBA"),(int(x),int(y)))
        rgba = np.array(canvas,dtype="float32")/255
        fixed = warped_hair(rgba,strength)
        fill_weight = float(smooth((pose-39)/3)*smooth((46-pose)/3))
        fixed = sleeve_folds(fixed,donor,0,fill_weight)
        out = Image.fromarray(np.rint(np.clip(fixed,0,1)*255).astype("uint8"),"RGBA")
        box = out.getbbox()
        out.crop(box).save(work/f"{name}.png",optimize=True)
        row[1:3] = map(str,box[:2])
        changed.append(pose)
    if changed != list(range(38,48)):
        raise ValueError(f"Unexpected visible source cels: {changed}")
    with path.open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    main(args.previous,args.work)
