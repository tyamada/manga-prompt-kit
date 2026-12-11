"""Render and measure the corrected 5 directions in the original audit's fixed camera."""
import argparse
import csv
import json
from pathlib import Path
import sys
import subprocess

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT.parent
AUDIT=DEV/"nagi-fullbody-new-art-v3-tracking-v2-angle-audit"
sys.path.insert(0,str(AUDIT))
import compare_angles as a
import importlib.util
module=importlib.util.spec_from_file_location("tracking_v3_verifier",ROOT/"source"/"verify_tracking.py")
v3=importlib.util.module_from_spec(module)
module.loader.exec_module(v3)

# v3 endpoints read from the same 640x960 render and at the same rows.
CONTOURS={
 -16: ((276,165),(334,165),(281,175),(324,175),(299,190)),
 -8: ((287,165),(347,165),(295,175),(338,175),(317,190)),
 0: ((292,165),(352,165),(301,175),(343,175),(322,190)),
 8: ((293,165),(353,165),(302,175),(344,175),(325,190)),
 16: ((307,165),(369,165),(320,175),(363,175),(348,190)),
}
EARS={
 -16: ((258,130,273,157),(335,130,363,163)),
 -8: ((266,130,274,156),(355,130,371,159)),
 0: ((269,130,280,156),(365,130,375,156)),
 8: ((265,130,282,156),(365,130,373,155)),
 16: ((280,130,303,160),(373,130,387,157)),
}


def picture(im):
    return im.crop(a.RECT).resize((332,336),Image.Resampling.LANCZOS)


def measure_ear_reveal(work,cubism):
    angles=(-16,-12,-8,-4,0,4,8,12,16)
    rows=[v3.tracking.row(ParamAngleX=x) for x in angles]
    runtime=ROOT/"runtime"
    refs=v3.tracking.read(next(runtime.glob("*.model3.json")))["FileReferences"]
    inputs=work/"ear-reveal.csv"
    raw=work/"ear-reveal.rgb"
    with inputs.open("w",newline="",encoding="ascii") as f:
        csv.writer(f).writerows(row.values() for row in rows)
    command=[str(cubism/"jre/bin/java.exe"),"-Djava.library.path="+str(cubism/"dll64"),
             "-Dlayer=ReferenceEar.*|SideHairEarOpening.*",
             "-cp",str(work)+";"+str(cubism/"lib/Live2DCubismCore.jar"),"RenderComparison",
             str(runtime/refs["Moc"]),",".join(str(runtime/file) for file in refs["Textures"]),
             str(inputs),",".join(rows[0])]
    with raw.open("wb") as f:
        subprocess.run(command,check=True,stdout=f)
    images=np.memmap(raw,mode="r",dtype=np.uint8,shape=(len(angles),960,640,3))
    counts=[]
    for angle,frame in zip(angles,images,strict=True):
        im=Image.fromarray(frame)
        screen_l=int(a.ear_mask(im,(240,115,320,178)).sum())
        screen_r=int(a.ear_mask(im,(320,115,400,178)).sum())
        counts.append({"angle":angle,"screen_left":screen_l,"screen_right":screen_r})
    return counts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    pose=[v3.tracking.row(ParamAngleX=i) for i in a.ANGLES]
    old=v3.tracking.render(v3.OLD/"runtime",pose,work,work,args.cubism,"angle-audit-v2")
    new=v3.tracking.render(ROOT/"runtime",pose,work,work,args.cubism,"angle-audit-v3")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    before=json.loads((AUDIT/"measurements.json").read_text(encoding="utf-8"))
    measured=[]
    page=Image.new("RGB",(1470,1885),v3.BG)
    draw=ImageDraw.Draw(page)
    label=v3.LABEL
    label(draw,20,8,"瀬尾凪　顔向き5方向の重ね合わせ",28)
    for x,name in ((50,"原画v2"),(410,"原画と試作v2"),(770,"原画と試作v3"),(1128,"試作v3")):
        label(draw,x,47,name,19)
    for row,angle in enumerate(a.ANGLES):
        art=a.aligned_reference(a.STEMS[row])
        v2=Image.fromarray(old[row])
        v3_image=Image.fromarray(new[row])
        prior=a.CONTOURS[angle],a.EARS[angle]
        _,old_masks=a.measurements(angle,art,v2)
        old_blend=a.overlay(art,v2,angle,old_masks)
        a.CONTOURS[angle]=prior[0][0],CONTOURS[angle]
        a.EARS[angle]=prior[1][0],EARS[angle]
        measure,new_masks=a.measurements(angle,art,v3_image)
        measure["ears"]["v3"]=measure["ears"].pop("v2")
        for item in measure["contour"].values():
            item["v3_xy"]=item.pop("v2_xy")
        measure["v2_reference_measurement"]=before[row]
        measured.append(measure)
        y=78+row*354
        label(draw,1,y+10,f"{angle:+d}°",16)
        for x,im in ((50,picture(art)),(410,old_blend),
                     (770,a.overlay(art,v3_image,angle,new_masks)),(1128,picture(v3_image))):
            page.paste(im,(x,y))
    for x,color,n in ((53,a.REFERENCE,"原画v2の耳・輪郭点"),(323,a.MODEL,"各試作の耳・輪郭点")):
        draw.ellipse((x,1857,x+12,1869),fill=color)
        label(draw,x+18,1850,n,16)
    page.save(out/"five-angle-v2-v3-overlay.png",optimize=True)
    counts=measure_ear_reveal(work,args.cubism)
    (out/"ear-reveal-sweep.json").write_text(json.dumps(counts,indent=2)+"\n",encoding="utf-8")
    (out/"five-angle-measurements.json").write_text(json.dumps(measured,indent=2,ensure_ascii=False)+"\n",
                                                     encoding="utf-8")


if __name__=="__main__":
    main()
