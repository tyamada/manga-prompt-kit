"""Match the interior ink and shading of Explain 02 while preserving the v154 silhouette."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v154/source"))
from prepare_v154 import ART, SCALE, copy_inputs, ease, write_json

# Taper the line and color correction before and after the reference pose.
WEIGHT={90:.07,91:.21,92:.53,93:.96,94:.68,95:.43,96:.23,97:.08}


def navy(rgb,alpha):
    r,g,b=np.moveaxis(rgb,-1,0)
    return (alpha>=.78)&(r<=168)&(g<=171)&(b-r>=4)


def match_shading(source,reference,left,top,strength):
    y,x=np.indices(source.shape[:2],dtype=np.float32)
    u,v=(x+left)*SCALE+20,(y+top)*SCALE
    target=cv2.remap(reference,u,v,cv2.INTER_LINEAR)
    color=source[...,:3].astype(np.float32)
    shared=navy(color,source[...,3]/255)&navy(target[...,:3],target[...,3]/255)
    distance=cv2.distanceTransform(shared.astype(np.uint8),cv2.DIST_L2,5)*SCALE
    # The front edge of the skirt slopes into the locks at the bottom.
    right=np.interp(v[:,0],[360,383,402,427],[267,266,260,252])[:,None]
    hair=ease((u-209)/7)*ease((right-u)/6)*ease((v-358)/8)*ease((429-v)/7)
    weight=strength*hair*ease((distance-.08)/1.0)
    delta=np.clip(target[...,:3]-color,-82,82)
    result=source.copy()
    result[...,:3]=np.rint(np.clip(color+delta*weight[...,None],0,255)).astype(np.uint8)
    return result


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(ART) as image:
        canvas=Image.new("RGBA",(640,960))
        canvas.paste(image.convert("RGBA").resize((600,960),Image.Resampling.LANCZOS),(20,0))
    reference=np.array(canvas,dtype=np.float32)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        origins={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose,strength in WEIGHT.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            source=np.array(image.convert("RGBA"))
        result=match_shading(source,reference,*origins[name],strength)
        assert np.array_equal(result[...,3],source[...,3])
        changed=int(np.any(result!=source,axis=2).sum())
        assert changed
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"motion_frame":pose-68,"sprite":name,"amount":strength,"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v154","tracking-v155")
                    .replace("追従 v154","追従 v155"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":ART.name,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
