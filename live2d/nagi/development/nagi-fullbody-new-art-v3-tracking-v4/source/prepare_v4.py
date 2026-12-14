"""Prepare the isolated v4 build inputs from the preserved v3 intermediates."""
import argparse
import csv
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
V3=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v3")


def replace_once(text,before,after):
    if text.count(before)!=1:
        raise ValueError(f"Unexpected v3 source around {before!r}")
    return text.replace(before,after,1)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v3_work",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    base,work=args.v3_work,args.work
    work.mkdir(exist_ok=True,parents=True)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as source:
        sprites=[row[0]+".png" for row in csv.reader(source)]
    names=["sprites.csv","placements.csv","head-landmarks.csv","head-warp.csv","ear-keys.csv",
           "feature-turn.csv","manifest.json","source-measurements.json","RenderComparison.class"]
    faces=[path.name for pattern in ("Lash*.png","Blink*.png","Sclera*.png","Brow*.png","Iris*.png",
                                    "Ear*.png","Mouth.png","Lip.png") for path in base.glob(pattern)]
    for file in [*sprites,*names,*faces,*(p.name for p in base.glob("*.motion3.json"))]:
        shutil.copyfile(base/file,work/file)
    text=(V3/"source"/"TrackingModel.java").read_text(encoding="utf-8")
    text=replace_once(text,'tracking-v3";','tracking-v4";')
    text=replace_once(text,"表情・追従 v3","表情・追従 v4")
    text=replace_once(text,"        xy[i+1]+=shoulder*exterior*dy;","        xy[i+1]+=shoulder*exterior*dy;\n        applyJawCorrection(xy,i,(float)weights[0]);")
    text=replace_once(text,"    static void headY(",(ROOT/"source"/"JawCorrection.inc").read_text(encoding="utf-8").rstrip()+"\n\n    static void headY(")
    (work/"TrackingModel.java").write_text(text,encoding="utf-8")


if __name__=="__main__":
    main()
