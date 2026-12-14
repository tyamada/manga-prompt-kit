"""Prepare v5 from v4 and add the independent, localized jaw-side warp."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
V4=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v4")


def replace_once(source,before,after):
    if source.count(before)!=1:
        raise ValueError(f"Unexpected v4 source around {before!r}")
    return source.replace(before,after,1)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v4_work",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    subprocess.run([sys.executable,str(V4/"source"/"prepare_v4.py"),str(args.v4_work),str(args.work)],check=True)
    path=args.work/"TrackingModel.java"
    text=path.read_text(encoding="utf-8")
    text=replace_once(text,'tracking-v4";','tracking-v5";')
    text=replace_once(text,"表情・追従 v4","表情・追従 v5")
    text=replace_once(text,"    static void headY(",(ROOT/"source"/"JawSideCorrection.inc").read_text(encoding="utf-8").rstrip()+"\n\n    static void headY(")
    text=replace_once(text,"void body(BuildNagi.Key selector,CDeformerGuid head)",
        "void body(BuildNagi.Key selector,CDeformerGuid head,BuildNagi.Key jaw)")
    text=replace_once(text,"        body(poses,head);","        body(poses,head,withValues(x,0,8,10,12,14,16));")
    text=replace_once(text,"            if(!root)points=BuildNagi.local(points);",
        "            if(entry.order==100&&entry.y<110){\n"
        "                setLocalJawKeys(mesh,selector,jaw,values,points,entry.order);\n"
        "                continue;\n"
        "            }\n"
        "            if(!root)points=BuildNagi.local(points);")
    path.write_text(text,encoding="utf-8")


if __name__=="__main__":
    main()
