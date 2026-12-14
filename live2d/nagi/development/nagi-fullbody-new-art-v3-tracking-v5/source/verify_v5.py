"""Compare v4 and v5 against the same five registered head drawings."""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT.parent
V4=DEV/"nagi-fullbody-new-art-v3-tracking-v4"
spec=importlib.util.spec_from_file_location("v4_verification",V4/"source"/"verify_v4.py")
v4=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v4)
tracking=v4.tracking
tracking.ROOT=ROOT
audit=v4.audit

# Neutral coordinates are those measured in the v4 audit. Update only the
# positive end after reading the contours from the v5 frame.
CONTOURS={**v4.CONTOURS,16:((308,165),(371,165),(318,175),(365,175),(352,190))}


def five_angles(before,after,out):
    page=Image.new("RGB",(1470,1885),v4.BG)
    draw=ImageDraw.Draw(page)
    label=v4.LABEL
    label(draw,20,8,"瀬尾凪　顎脇の輪郭を5方向で比較",28)
    for x,name in ((50,"原画v2"),(410,"原画と試作v4"),(770,"原画と試作v5"),(1128,"試作v5")):
        label(draw,x,47,name,19)
    report=[]
    for index,angle in enumerate(audit.ANGLES):
        art=audit.aligned_reference(audit.STEMS[index])
        frames=[Image.fromarray(variant[index]) for variant in (before,after)]
        ref_outline=audit.CONTOURS[angle][0]
        audit.EARS[angle]=audit.EARS[angle][0],v4.ear.EARS[angle]
        entry={"angle":angle}
        blends=[]
        for name,outline,frame in zip(("v4","v5"),(v4.CONTOURS[angle],CONTOURS[angle]),frames,strict=True):
            audit.CONTOURS[angle]=ref_outline,outline
            data,masks=audit.measurements(angle,art,frame)
            blends.append(audit.overlay(art,frame,angle,masks))
            for feature in data["contour"].values():
                feature[f"{name}_xy"]=feature.pop("v2_xy")
            data["ears"][name]=data["ears"].pop("v2")
            entry[name]=data
        report.append(entry)
        y=78+index*354
        label(draw,1,y+10,f"{angle:+d}°",16)
        crop=lambda im:im.crop(audit.RECT).resize((332,336),Image.Resampling.LANCZOS)
        for x,im in ((50,crop(art)),(410,blends[0]),(770,blends[1]),(1128,crop(frames[1]))):
            page.paste(im,(x,y))
    for x,col,text in ((53,audit.REFERENCE,"原画v2の輪郭点"),(322,audit.MODEL,"各試作の輪郭点")):
        draw.ellipse((x,1857,x+12,1869),fill=col)
        label(draw,x+18,1850,text,16)
    page.save(out/"five-angle-v4-v5-overlay.png",optimize=True)
    tracking.dump(out/"five-angle-measurements.json",report)


def check_stable_areas(before,after):
    counts={}
    for i,angle in enumerate(audit.ANGLES):
        delta=np.max(np.abs(before[i].astype(np.int16)-after[i].astype(np.int16)),axis=2)
        if angle!=16:
            count=int((delta>2).sum())
            if count>36:
                raise ValueError(f"Unexpected changes at {angle}: {count} pixels")
        else:
            count=int((delta[189:193,350:355]>10).sum())
            if count>2:
                raise ValueError(f"The chin apex area changed at {angle}: {count} pixels")
        counts[str(angle)]=count
    return counts


def comparison_movie(old,new,rows,labels,audio,work,out):
    # The v4 renderer uses the same inset and encoder. Change only the labels
    # supplied to it and the output filenames for the next comparison.
    saved=v4.LABEL
    def label(draw,x,y,text,size):
        saved(draw,x,y,{"v3":"v4","v4":"v5"}.get(text,text),size)
    v4.LABEL=label
    try:
        v4.movie(old,new,rows,labels,audio,work,out)
    finally:
        v4.LABEL=saved
    (out/"tracking-v3-v4-ritsu.mp4").replace(out/"tracking-v4-v5-ritsu.mp4")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--voice",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=tracking.package(work)
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    rows=v4.placement_rows()
    old=tracking.render(V4/"runtime",rows,work,work,args.cubism,"v4-angle-matrix")
    new=tracking.render(runtime,rows,work,work,args.cubism,"v5-angle-matrix")
    five_angles(old,new,out)
    stable=check_stable_areas(old,new)
    v4.V3=V4
    v4.ROOT=ROOT
    ears=v4.compare_ears(work,args.cubism)
    tracking.dump(out/"ear-reveal-check.json",ears)
    if args.quick:
        return
    manifest=tracking.read(work/"manifest.json")
    sweeps=v4.v3.head_sweep(work,runtime,args.cubism)
    controls=tracking.checks(work,runtime,args.cubism,manifest)
    tracking.dump(out/"core-verification.json",
                  {"isolated_controls":len(controls),"samples":controls,"sweeps":sweeps,
                   "ear_drawables_byte_identical":ears["byte_identical"],"unchanged_region_check":stable})
    if args.voice:
        rows,audio,labels=v4.v3.voice_timeline(manifest,args.voice)
        old=tracking.render(V4/"runtime",rows,work,work,args.cubism,"v4-voice")
        new=tracking.render(runtime,rows,work,work,args.cubism,"v5-voice")
        comparison_movie(old,new,rows,labels,audio,work,out)


if __name__=="__main__":
    main()
