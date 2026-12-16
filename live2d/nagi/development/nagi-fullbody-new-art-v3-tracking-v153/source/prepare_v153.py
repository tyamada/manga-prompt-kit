"""Bring the shading inside the Explain 02 hair strands closer to the drawing."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v152/source"))
from prepare_v152 import ART, POSES, SCALE, copy_inputs, ease, write_json

WEIGHTS={91:.16,92:.42,93:.68,94:.51,95:.28,96:.14}


def dark_hair(rgb, alpha):
    red,green,blue=np.moveaxis(rgb,-1,0)
    return (alpha>.94)&(red<119)&(green<138)&(blue-red>4)


def hue_fit(source,art,origin,pose):
    y,x=np.indices(source.shape[:2],dtype=np.float32)
    x=(x+origin[0])*SCALE+20
    y=(y+origin[1])*SCALE
    _,dx,dy=POSES[pose]
    target=cv2.remap(art,x-dx,y-dy,cv2.INTER_LINEAR)
    color=source[...,:3].astype(np.float32)
    alpha=source[...,3].astype(np.float32)/255
    actual_hair=dark_hair(color,alpha)
    reference_hair=dark_hair(target[...,:3],target[...,3]/255)
    # Work inside both drawings so cuff, skirt, and gaps between locks stay intact.
    common=actual_hair&reference_hair
    distance=cv2.distanceTransform(common.astype(np.uint8),cv2.DIST_L2,5)*SCALE
    right=np.interp(y[:,0],[365,384,405,425],[261,266,262,253])[:,None]
    region=ease((x-207)/9)*ease((right-x)/11)*ease((y-363)/11)*ease((425-y)/11)
    weight=WEIGHTS[pose]*region*ease((distance-.65)/1.35)
    difference=target[...,:3]-color
    correction=np.clip(difference,-43,43)*weight[...,None]
    result=source.copy()
    result[...,:3]=np.rint(np.clip(color+correction,0,255)).astype(np.uint8)
    assert np.array_equal(result[...,3],source[...,3])
    return result


def main(base,work,out,artwork):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(artwork) as image:
        art=Image.new("RGBA",(640,960))
        art.paste(image.convert("RGBA").resize((600,960),Image.Resampling.LANCZOS),(20,0))
    reference=np.array(art,dtype=np.float32)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        sprites={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose,weight in WEIGHTS.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            source=np.array(image.convert("RGBA"))
        result=hue_fit(source,reference,sprites[name],pose)
        changed=int(np.any(result!=source,axis=2).sum())
        assert changed,pose
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"motion_frame":pose-68,"sprite":name,"shade_weight":weight,"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v152","tracking-v153")
                    .replace("追従 v152","追従 v153"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"artwork":artwork.name,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--artwork",type=Path,default=ART)
    main(**vars(parser.parse_args()))
