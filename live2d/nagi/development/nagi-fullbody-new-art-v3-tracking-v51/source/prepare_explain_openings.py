"""Match the shoulder and narrow silhouette openings in explanation poses 01, 02 and 04."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v50/source"))
from prepare_explain_shoulder_hair import Y_CALIBRATION, SHIFT, ease, inputs

# Numeric values here are sprite exposure IDs and original 640 x 1024 artwork coordinates.
SHOULDER_SEGMENTS = (
    ([73, 78, 82, 88, 93, 95], [0, .56, 1., .78, .96, .50]),
    ([114, 117, 121, 126, 129], [.35, .96, .75, .30, 0]),
)
GAPS = (
    (82, (219, 390, 241, 428), [390,397,403,411,419,428],
     [227.6,227.6,227.5,228.8,230.3,233.9], 4, 5, 1.05),
    (93, (218, 388, 242, 430), [388,396,402,410,420,430],
     [227.0,226.8,226.4,227.8,230.2,234.4], 4, 5, 1.08),
    (117, (165, 487, 180, 507), [487,493,498,502,507],
     [169.4,169.9,171.2,172.6,173.2], 3, 4, .97),
)


def fit_shoulder(image, left, top, strength):
    original = np.array(image)
    tile = original[208-top:337-top,195-left:269-left]
    source = tile.astype("float32")/255
    y,x = np.mgrid[:tile.shape[0],:tile.shape[1]].astype("float32")
    edge = (source[...,3]>.5).argmax(axis=1)
    kernel = np.array([1,2,3,4,5,4,3,2,1],dtype="float32")/25
    smooth_edge = np.convolve(np.pad(edge,4,mode="edge"),kernel,mode="valid")[:,None]
    upper_shoulder = ease((322-(y[:,0]+208))/26)
    amount = np.interp(y[:,0]+208,Y_CALIBRATION,SHIFT)*strength*upper_shoulder
    amount = amount.astype("float32")[:,None]
    weight = ease((smooth_edge+17-x)/np.maximum(3,17-amount))
    offset = (amount*weight).astype("float32")
    premultiplied = source.copy()
    premultiplied[...,:3] *= source[...,3:4]
    moved = cv2.remap(premultiplied,x-offset,y,cv2.INTER_LINEAR)
    np.divide(moved[...,:3],moved[...,3:4],out=moved[...,:3],where=moved[...,3:4]>0)
    changed = offset>.015
    tile[changed] = np.rint(np.clip(moved[changed],0,1)*255).astype("uint8")
    return Image.fromarray(original,"RGBA")


def reveal(image, left, top, spec, exposure):
    key, (x0,y0,x1,y1), ys, xs, rise, fall, width = spec
    ramp = rise if exposure <= key else fall
    strength = float(ease(1-abs(exposure-key)/(ramp+1)))
    if strength == 0:
        return image
    y,x = np.mgrid[y0:y1,x0:x1]
    edge = abs(x-np.interp(y,ys,xs))
    taper = ease((y-y0)/4) * ease((y1-y)/3)
    # Use fractional alpha at the edge and full transparency in the narrow opening.
    correction = strength * taper * ease((width+1.15-edge)/1.15)
    result = np.array(image)
    alpha = result[y0-top:y1-top,x0-left:x1-left,3]
    alpha[:] = np.rint(alpha*(1-correction)).astype("uint8")
    return Image.fromarray(result,"RGBA")


def prepare(base, work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v50","tracking-v51")
                    .replace("追従 v50","追従 v51"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        rows={r[0]:r for r in csv.reader(stream)}
    for exposure in range(73,130):
        shoulder=next((float(np.interp(exposure,keys,weights))
                       for keys,weights in SHOULDER_SEGMENTS if keys[0]<=exposure<=keys[-1]),0.)
        gaps=[spec for spec in GAPS if spec[0]-spec[4]<=exposure<=spec[0]+spec[5]]
        if not shoulder and not gaps:
            continue
        name=f"ExplainJoined47_{exposure:03d}"
        _,left,top,*_=rows[name]
        left,top=int(left),int(top)
        path=work/(name+".png")
        with Image.open(path) as source:
            image=source.convert("RGBA")
        if shoulder:
            image=fit_shoulder(image,left,top,shoulder)
        for spec in gaps:
            image=reveal(image,left,top,spec,exposure)
        image.save(path,optimize=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
