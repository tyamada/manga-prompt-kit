"""Resolve the under-cuff fold and diagonal crease without shifting the cuff."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("96")+"95")
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v94/source"))
from prepare_v94 import ART, FRAME, HEIGHT, HOLD, POSE, SCALE, WIDTH, edge_trace, ease, inputs, read_rgba, remap, save_rgba
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v93/source"))
from prepare_v93 import seam_band
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v88/source"))
from prepare_v88 import hand_coordinates, lavender, read_sprite

EDGE_ROWS = np.arange(305,340)


def shade_band(x,y,edge):
    """Two narrow ridges, inside the fabric and away from the stitch line."""
    contour = np.interp(y[:,0],EDGE_ROWS,edge).astype(np.float32)[:,None]
    inside = ease((x-contour-2.65)/2.2)
    cuff_ridge = np.interp(y[:,0],(316,320,326,332),(202,202,203,205)).astype(np.float32)[:,None]
    diagonal = np.interp(y[:,0],(317,323,332,341,346),(231,229,226,223,221)).astype(np.float32)[:,None]
    cuff = ease((6-abs(x-cuff_ridge))/3.4)*ease((y-317)/3.2)*ease((333-y)/4.3)
    forearm = ease((6.5-abs(x-diagonal))/3.8)*ease((y-317)/4)*ease((348-y)/6)
    return np.maximum(cuff,forearm)*inside*(1-seam_band(x,y))


def key_delta(cel,x0,y0,before,art):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    sy,sx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    u,v = (sx-20)/SCALE-x0,sy/SCALE-y0
    a = cel[...,3:]
    initial = cel[...,:3]*a
    initial_frame = remap(initial,u,v)
    corrected = initial.copy()
    donor = remap(art,x,y)
    observed = remap(before,x,y)
    support = (shade_band(x,y,edge_trace(before))*ease((a[...,0]-.985)/.014) *
               ease(np.minimum(lavender(observed),lavender(donor))/.64))
    for _ in range(5):
        predicted = before+remap(corrected,u,v)-initial_frame
        err = remap(np.clip(art-predicted,-.15,.15),x,y)
        corrected = np.clip(corrected+err*(support*.63)[...,None],0,a)
    return (corrected-initial)/np.maximum(a,1e-6)


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for name in [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
                 *(f"{kind}{i}.png" for kind in ("ThinkSkin","ThinkBrowExtension") for i in indices)]:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v95","tracking-v96")
                    .replace("追従 v95","追従 v96"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        poses = {int(row[4]):row for row in csv.reader(stream) if row[0].startswith("WaveJoined19_")}
    peak = poses[POSE]
    name,x0,y0 = peak[:3]
    cel = read_rgba(base/(name+".png"))
    with Image.open(work/ART) as image:
        art = np.asarray(image.convert("RGB"),dtype=np.float32)/255
    raw = np.memmap(base/"v95-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    before = raw[HOLD+FRAME].astype(np.float32)/255
    delta = key_delta(cel,int(x0),int(y0),before,art)
    cel[...,:3] += delta
    save_rgba(work/(name+".png"),cel)

    # Carry only low-frequency shading to either side of the key.
    soft = cv2.GaussianBlur(delta,(0,0),1.6)
    center,direction = hand_coordinates(read_sprite(base,peak))
    for offset in (-2,-1,1,2):
        row = poses[POSE+offset]
        name,x,y = row[:3]
        cel = read_rgba(base/(name+".png"))
        current_center,current_direction = hand_coordinates(read_sprite(base,row))
        cos = np.dot(direction,current_direction)
        sin = direction[0]*current_direction[1]-direction[1]*current_direction[0]
        yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
        u = (xx+int(x))*SCALE+20-current_center[0]
        v = (yy+int(y))*SCALE-current_center[1]
        src_x = (u*cos+v*sin+center[0]-20)/SCALE-int(x0)
        src_y = (-u*sin+v*cos+center[1])/SCALE-int(y0)
        strength = .22 if abs(offset)==1 else .07
        inside = (strength*lavender(cel[...,:3])*ease((cel[...,3]-.985)/.014))[...,None]
        cel[...,:3] += remap(soft,src_x,src_y)*inside
        save_rgba(work/(name+".png"),cel)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
