"""Fit the outer back-hair edge to the explanation artwork above the right sleeve."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs

# These coordinates are on the original 640 x 1024 artwork canvas.
Y_CALIBRATION = [208, 217, 229, 240, 250, 265, 276, 287, 298, 309, 322, 337]
SHIFT = [0, .9, 2.05, 3.2, 4.75, 5.6, 5.9, 4.85, 3.45, 2.2, .65, 0]
WEIGHTS = dict(zip(range(96,114), [.09,.16,.24,.34,.46,.60,.74,.89,1.,.89,.76,.65,
                                    .54,.44,.34,.24,.16,.08], strict=True))


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def adjust(sprite, left, top, strength):
    a = np.array(sprite)
    x0, x1, y0, y1 = 195, 269, 208, 337
    tile = a[y0-top:y1-top, x0-left:x1-left]
    y,x = np.mgrid[:tile.shape[0], :tile.shape[1]].astype("float32")
    source = tile.astype("float32") / 255
    edge = (source[..., 3] > .50).argmax(axis=1)[:, None]
    shift = (np.interp(y[:,0]+y0,Y_CALIBRATION,SHIFT)*strength)[:,None].astype("float32")
    light_cloth = (source[..., :3].mean(axis=2) > .49) & (source[..., 3] > .9)
    after_edge = x >= edge + 3
    first_light = np.where(light_cloth & after_edge,x,tile.shape[1]).min(axis=1)[:,None]
    end = np.minimum(edge+18, np.maximum(edge+9,first_light-1))
    weight = ease((end-x)/np.maximum(2,end-edge-shift))
    shift_map = (shift*weight).astype("float32")

    premultiplied = source.copy()
    premultiplied[..., :3] *= source[..., 3:4]
    moved = cv2.remap(premultiplied, x-shift_map, y, cv2.INTER_LINEAR)
    np.divide(moved[..., :3], moved[..., 3:4], out=moved[..., :3],
              where=moved[..., 3:4] > 0)
    changed = shift_map > .015
    tile[changed] = np.rint(np.clip(moved[changed],0,1)*255).astype("uint8")
    return Image.fromarray(a,"RGBA")


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v49", "tracking-v50")
                    .replace("追従 v49", "追従 v50"), encoding="utf-8")
    with (base/"sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = {row[0]:row for row in csv.reader(stream)}
    for exposure,strong in WEIGHTS.items():
        name = f"ExplainJoined47_{exposure:03d}"
        _,left,top,*_ = rows[name]
        path = work/(name+".png")
        with Image.open(path) as sprite:
            edited = adjust(sprite.convert("RGBA"),int(left),int(top),strong)
        edited.save(path,optimize=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
