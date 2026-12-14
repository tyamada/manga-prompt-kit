"""Render gesture samples and facial combinations with local Cubism Core."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from package_runtime import NAME, ROOT, POSE
from preview_runtime import NEW, BASE, SIZE, render

FACE = [("open",1,1),("both half",.5,.5),("both closed",0,0),
        ("right closed",1,0),("left closed",0,1),
        ("left half",.5,1),("right half",1,.5)]


def sheet(frames, cols, cell, font, labels, filepath, bounds=None):
    w,h=cell
    board=Image.new("RGB",(w*cols,h*((len(frames)+cols-1)//cols)),"#f4f5f8")
    draw=ImageDraw.Draw(board)
    for i,frame in enumerate(frames):
        x=(i%cols)*w
        y=(i//cols)*h
        art=Image.fromarray(frame)
        if bounds:
            shift=64 if labels[i].startswith("Bow") else 0
            art=art.crop((bounds[0],bounds[1]+shift,bounds[2],bounds[3]+shift))
        art.thumbnail((w,h-24),Image.Resampling.LANCZOS)
        board.paste(art,(x+(w-art.width)//2,y+22))
        draw.text((x+w//2,y+3),labels[i],font=font,anchor="mt",fill="#202a41")
    board.save(filepath)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work","cubism","font"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    rows=[{**BASE,POSE:p} for p in (0,1.5,3,5,7.5,8,10,12.5,13,15,17,19,20,0)]
    pose_labels=[f"Pose {r[POSE]:g}" for r in rows]
    for direction in (-8,0,8):
        for i,(name,left,right) in enumerate(FACE):
            pose_labels.append(f"X {direction:+} / {name}")
            rows.append({**BASE,POSE:0,"ParamAngleX":direction,"ParamEyeLOpen":left,"ParamEyeROpen":right,
                         "ParamEyeBallX":.35 if i%2 else -.35,"ParamEyeBallY":.17 if i%2 else -.17,
                         "ParamMouthOpenY":.6 if i%2 else 0,"ParamBreath":i%2})
    pose_labels += ["Bow / speech","Shift / speech"]
    for pose in (13,17):
        rows.append({**BASE,POSE:pose,"ParamMouthOpenY":.65,"ParamEyeLOpen":.5,"ParamAngleZ":5})
    frames=render(NEW,rows,args.work,args.work,args.cubism,"core-check")
    face=ImageFont.truetype(str(args.font),14)
    dest=ROOT/"preview"
    sheet(frames[:14],7,(170,254),face,pose_labels[:14],dest/"core-poses.png")
    sheet(frames[14:],7,(155,174),face,pose_labels[14:],dest/"core-face.png",(220,22,420,220))
    differences = [int(np.abs(frames[0].astype(np.int16)-frames[i]).sum()) for i in (3,6,9,12,13)]
    if max(differences)>9000:
        raise ValueError("One of the duplicate idle art poses deviates from global idle")
    (dest/"core-verification.json").write_text(json.dumps({
        "runtime":NAME,"frame_size_px":SIZE,"rendered_states":len(frames),
        "comparisons":pose_labels,"duplicate_idle_rgb_absolute_differences":differences,
        "input":"direct Cubism Core parameters",
    },indent=2)+"\n")


if __name__ == "__main__":
    main()
