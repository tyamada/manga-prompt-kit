"""Match the sleeve and rear-hair boundary to idle over the opening and closing cels."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v150/source"))
from prepare_v150 import SCALE, copy_inputs, write_json

# Render-pixel coordinates. Leave the hand, scarf, and lower body outside the edit.
AREA = (183, 209, 275, 411)
IDLE_WEIGHT = {73: .66, 74: .38, 75: .17, 127: .17, 128: .40, 129: .73}


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def premultiply(rgba):
    pixels = rgba.astype(np.float32) / 255
    pixels[..., :3] *= pixels[..., 3:4]
    return pixels


def first_edge(alpha, x, y, left, top):
    # Find the first solid pixel of the outer hair/sleeve silhouette on each row.
    # A median across nearby rows avoids carrying narrow stray strands into the shift.
    a = cv2.remap(alpha, x - left, y - top, cv2.INTER_LINEAR)
    solid = a >= .58
    return np.where(solid.any(axis=1), solid.argmax(axis=1), np.nan)


def smooth_edge(cel, idle, origin, idle_origin, strength):
    left, top = origin
    il, it = idle_origin
    x0, y0, x1, y1 = AREA
    l = max(0, int((x0 - 20) / SCALE) - left)
    r = min(cel.shape[1], int(np.ceil((x1 - 20) / SCALE)) - left)
    t = max(0, int(y0 / SCALE) - top)
    b = min(cel.shape[0], int(np.ceil(y1 / SCALE)) - top)
    iy, ix = np.indices((b-t, r-l), dtype=np.float32)
    x, y = ix + left + l, iy + top + t
    a, z = premultiply(cel), premultiply(idle)
    current_edge = first_edge(a[..., 3], x, y, left, top)
    idle_edge = first_edge(z[..., 3], x, y, il, it)
    offsets = np.nan_to_num(idle_edge - current_edge).astype(np.float32)
    offsets = cv2.medianBlur(offsets[:, None], 5).ravel()
    offsets = np.clip(offsets, -9, 9)[:, None]
    gx, gy = x*SCALE + 20, y*SCALE
    feather = ease((gy-y0)/32) * ease((y1-gy)/24) * ease((x1-gx)/24)
    amount = strength * feather
    # Align both outlines before mixing so there is only one edge in the transition.
    active = cv2.remap(a, x-left-offsets*amount, y-top, cv2.INTER_LINEAR)
    rest = cv2.remap(z, x-il+offsets*(1-amount), y-it, cv2.INTER_LINEAR)
    mixed = active*(1-amount[...,None]) + rest*amount[...,None]
    mixed[..., :3] /= np.maximum(mixed[..., 3:4], 1e-6)
    section = np.rint(np.clip(mixed,0,1)*255).astype(np.uint8)
    result = cel.copy()
    changed = result[t:b,l:r]
    changed[amount>0] = section[amount>0]
    return result


def prepare(base, work, out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        sprites = {name: (int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    with Image.open(base/"Body0000.png") as image:
        idle = np.array(image.convert("RGBA"))
    edits=[]
    for pose, strength in IDLE_WEIGHT.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            cel=np.array(image.convert("RGBA"))
        result=smooth_edge(cel,idle,sprites[name],sprites["Body0000"],strength)
        assert result.shape==cel.shape
        changed=np.any(result!=cel,axis=2)
        assert changed.any(),pose
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"pose":pose,"sprite":name,"idle_weight":strength,"changed_texels":int(changed.sum())})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v150","tracking-v151")
                    .replace("追従 v150","追従 v151"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"area_render_px":AREA,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
