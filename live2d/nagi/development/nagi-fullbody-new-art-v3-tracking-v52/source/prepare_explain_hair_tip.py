"""Taper the narrow screen-left hair tip during the explanation palm turn."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v51/source"))
from prepare_explain_openings import ease, inputs

# The model's coordinates here are those of the 640 x 1024 source cel.
TIP = (221, 426, 242, 447)
EXPOSURES = {90:.07, 91:.18, 92:.40, 93:1., 94:.40, 95:.18, 96:.07}


def taper_tip(image, left, top, amount):
    pixels=np.array(image)
    x0,y0,x1,y1=TIP
    y,x=np.mgrid[y0:y1,x0:x1]
    spine=np.interp(y,[426,430,433,436,439,444,446],
                    [227.1,229.0,230.4,232.1,234.0,237.0,238.1])
    width=ease((4.8-abs(x-spine))/2.8)
    tail=ease((y-427.5)/7.2)
    alpha=pixels[y0-top:y1-top,x0-left:x1-left,3]
    alpha[:]=np.rint(alpha*(1-width*tail*amount)).astype("uint8")
    return Image.fromarray(pixels,"RGBA")


def prepare(base, work):
    work.mkdir(parents=True,exist_ok=True)
    for name in inputs(base):
        copyfile(base/name,work/name)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v51","tracking-v52")
                    .replace("追従 v51","追従 v52"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        rows={row[0]:row for row in csv.reader(stream)}
    for exposure,amount in EXPOSURES.items():
        name=f"ExplainJoined47_{exposure:03d}"
        _,left,top,*_=rows[name]
        path=work/(name+".png")
        with Image.open(path) as sprite:
            adjusted=taper_tip(sprite.convert("RGBA"),int(left),int(top),amount)
        adjusted.save(path,optimize=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
