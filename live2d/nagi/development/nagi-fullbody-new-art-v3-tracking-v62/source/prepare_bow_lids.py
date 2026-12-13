"""Register the bow's upper lash and closed eyelid before transferring the stroke."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs

HELPERS = """    static float lidInk(double[] profile,float x){
        float column=Math.max(0,Math.min(8,(x+1)*4));
        int left=Math.min(7,(int)column);
        return (float)(profile[left]+(column-left)*(profile[left+1]-profile[left]));
    }

    static float openLidInk(float ink,float x,float openness,float happy,float surprise,double height){
        float curved=Math.max(0,1-x*x);
        float scale=openness*(float)height*(1-.24f*happy+(ink<0?.45f:.28f)*surprise);
        return ink*scale+(1.65f*(1-openness)-happy*.67f)*curved;
    }

"""
LASH = """        var strokeShape=List.of(open,smile,angle,surprise,
                                withValues(bowClose,0,.58f,.72f,1));
        var ink=csv("bow-lid-ink.csv");
        boolean near=side.equals("R");
        double[] upperInk=ink[near?0:2], closedInk=ink[near?1:3];
        featureForms(lash,strokeShape,153,30,15,4,8,(xy,v)->{
            float alpha=aperture.apply(xy,v);
            if(v.get(4)<.72f)return alpha;
            if(v.get(4)==.72f){
                var fit=artKeys.get(v.get(2));
                int col=near?0:1;
                float openNow=v.get(0)*(1-v.get(4)),happy=v.get(1);
                for(int i=0;i<xy.length;i+=2){
                    float x=(xy[i]-CX)/(15f*(float)fit[11+col]);
                    float curved=Math.max(0,1-x*x);
                    float target=lidInk(closedInk,x)-3.8f*happy*curved-6f*openNow;
                    xy[i+1]+=target-openLidInk(lidInk(upperInk,x),x,openNow,happy,v.get(3),fit[13+col]);
                }
            }
            return 0;
        });
"""
BLINK = """        featureForms(eyelid,strokeShape,154,30,15,3,8,(xy,v)->{
            int col=near?0:1;
            double[] fit=artKeys.get(v.get(2));
            float bow=v.get(4),openNow=v.get(0)*(1-bow),happy=v.get(1);
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/15;
                float curved=Math.max(0,1-x*x);
                xy[i]=CX+(xy[i]-CX)*(float)fit[11+col];
                xy[i+1]-=3.8f*happy*curved;
                if(bow==.58f&&openNow>.10f){
                    float target=openLidInk(lidInk(upperInk,x),x,openNow,happy,v.get(3),fit[13+col]);
                    float shift=target-lidInk(closedInk,x)+3.8f*happy*curved;
                    xy[i+1]+=shift*fade(openNow/.24f);
                }
                if(bow==.72f)xy[i+1]-=6f*openNow;
            }
            return bow==.72f?1:1-fade(openNow/.22f);
        });
"""


def ink_profile(path):
    with Image.open(path) as image:
        alpha = np.asarray(image.convert("RGBA"), dtype=np.float32)[:, :, 3]
    height, width = alpha.shape
    y = (np.arange(height) + .5) * 15 / height - 7.5
    centroids = np.average(np.broadcast_to(y[:, None], alpha.shape), axis=0,
                           weights=alpha + 1e-8)
    extent = alpha.sum(axis=0) > alpha.sum(axis=0).max() * .16
    x = np.flatnonzero(extent)
    return np.interp(np.linspace(0, width - 1, 9), x, centroids[x])


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv"]:
        copyfile(base / name, work / name)
    with (work / "bow-lid-ink.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(ink_profile(base / f"{name}.png")
                                    for name in ("LashR", "BlinkR", "LashL", "BlinkL"))

    java = work / "TrackingModel.java"
    source = java.read_text(encoding="utf-8").replace("tracking-v61", "tracking-v62")
    source = source.replace("追従 v61", "追従 v62")
    first = source.index("    void eye(")
    last = source.index("    void brow(", first)
    eye = source[first:last]
    eye = eye.replace("        featureForms(lash,shape,153,30,15,4,8,aperture);\n", LASH)
    eye = eye.replace("featureForms(sclera,shape,150,30,15,4,8,aperture);",
                      "featureForms(sclera,shape,150,30,15,4,8,(xy,v)->"
                      "aperture.apply(xy,v)*(v.get(4)==.72f?.65f:1));")
    eye = eye.replace("return alpha*fade((v.get(0)*(1-v.get(4))-.06f)/.28f);",
                      "return v.get(4)>=.72f?0:alpha*fade((v.get(0)*(1-v.get(4))-.06f)/.28f);")
    eye = eye.replace("return fade(v.get(2)*(1-v.get(3))/.19f);",
                      "return fade(v.get(2)*(1-v.get(3))/.19f)*(v.get(3)==.72f?.85f:1);")
    start = eye.index("        featureForms(eyelid,")
    finish = eye.index("        featureForms(iris,", start)
    java.write_text(source[:first] + HELPERS + eye[:start] + BLINK + eye[finish:] + source[last:],
                    encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
