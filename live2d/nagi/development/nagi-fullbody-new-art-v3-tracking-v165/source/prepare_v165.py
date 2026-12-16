"""Taper the detached hair fringe below the Explain F023 cuff."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v157/source"))
from prepare_v157 import SCALE, copy_inputs, ease, write_json


SPRITE = "ExplainJoined47_091"
REFERENCE = DEV/"nagi-fullbody-new-art-v3-tracking-v162/preview/registered-art/explain-023.png"
# Position along the detached wisp, below the cuff and before the intact lock.
ROWS = (375,377,379,381,383,385,387)
CENTERS = (196.5,195.0,192.5,190.6,189.0,188.6,188.1)


def main(base,work,output):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        row = next(row for row in csv.reader(stream) if row[0]==SPRITE)
    left,top = map(int,row[1:3])
    path = work/f"{SPRITE}.png"
    with Image.open(path) as image:
        original = np.asarray(image.convert("RGBA"))

    v,u = np.indices(original.shape[:2],dtype=np.float32)
    x,y = (u+left)*SCALE+20,(v+top)*SCALE
    centers = np.interp(y[:,0],ROWS,CENTERS)[:,None]
    edge = ease((7.2-np.abs(x-centers))/2.6)*ease((y-374.7)/2.2)*ease((387.4-y)/1.7)
    with Image.open(REFERENCE) as image:
        reference = np.array(image.getchannel("A"))
    ref_opacity = cv2.remap(reference,x,y,cv2.INTER_LINEAR)
    r,g,b,alpha = np.moveaxis(original.astype(np.int16),-1,0)
    skin = (r-g>11)&(g-b>1)
    fringe = (~skin)&(alpha<=134)&(ref_opacity<10)
    strength = edge*fringe
    result = original.copy()
    result[...,3] = np.rint(alpha*(1-.99*strength)).astype(np.uint8)
    changed = result[...,3]!=original[...,3]
    assert 15<=int(changed.sum())<=200
    assert np.array_equal(result[...,:3],original[...,:3])
    assert not np.any(changed&skin)
    Image.fromarray(result).save(path,optimize=True)

    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v164","tracking-v165")
                    .replace("追従 v164","追従 v165"),encoding="utf-8")
    preview = output/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"frame":23,"mesh":SPRITE,"reference":REFERENCE.name,
              "texture_samples":int(changed.sum()),
              "render_bounds":[float(x[changed].min()),float(y[changed].min()),
                               float(x[changed].max()),float(y[changed].max())]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
