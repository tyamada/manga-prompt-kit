"""Taper the final little-finger fringe samples at the authored F025 pose."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v160/source"))
from prepare_v160 import REFERENCE, SCALE, copy_inputs, write_json

SPRITE="ExplainJoined47_093"
# (x, y, opacity ceiling) on the fixed comparison canvas. These five texels
# contribute only to the stair-stepped exterior fringe of the little finger.
EDGE=((196.25,361.875,8),(195.3125,362.8125,19),(194.375,363.75,27),
      (193.4375,364.6875,29),(192.5,365.625,24))


def main(base,work,out):
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        origins={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    left,top=origins[SPRITE]
    path=work/f"{SPRITE}.png"
    with Image.open(path) as image:
        cel=np.array(image.convert("RGBA"))
    with Image.open(REFERENCE) as image:
        art_alpha=np.array(image.getchannel("A"))
    result=cel.copy()
    edits=[]
    for x,y,ceiling in EDGE:
        u=round((x-20)/SCALE-left)
        v=round(y/SCALE-top)
        alpha=int(cel[v,u,3])
        # This is a soft edge, not the opaque finger or the navy hair.
        color=cel[v,u,:3].astype(int)
        assert alpha<95 and color[0]>color[2]+8
        assert art_alpha[round(y),round(x)]<180
        result[v,u,3]=min(alpha,ceiling)
        edits.append({"render_xy":[x,y],"texture_xy":[u,v],"alpha_before":alpha,"alpha_after":int(result[v,u,3])})
    assert np.array_equal(cel[...,:3],result[...,:3])
    Image.fromarray(result).save(path,optimize=True)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v160","tracking-v161")
                    .replace("追従 v160","追従 v161"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":REFERENCE.name,"motion_frame":25,"sprite":SPRITE,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
