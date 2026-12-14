"""Compare the tapered hair tip and the unmodified poses in explanation."""
import argparse
import json
from pathlib import Path
import sys
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v48/source"))
from verify_explain_hair import align_before, read_vts, ARM
from compare_baseline import annotated_body, body_image, exterior, model_mask, pair_measures

FONT="C:/Windows/Fonts/YuGothM.ttc"
TIP=(225,396,243,419)


def measure(work, output):
    clips=[np.memmap(work/f"phase25-explain-v{v}.rgb",mode="r",dtype="uint8",
                    shape=(170,960,640,3)) for v in (51,52)]
    art,alpha=body_image("explain-02")
    ref=exterior(alpha)
    frames=[clip[50] for clip in clips]
    masks=[exterior(model_mask(frame)) for frame in frames]
    comparisons={}
    for version,mask in zip((51,52),masks):
        comparisons[str(version)]={"arm_roi":pair_measures(ref,mask,ARM),
                                   "hair_tip_roi":pair_measures(ref,mask,TIP)}
    a,b=clips
    differences=[]
    for i,(left,right) in enumerate(zip(a,b)):
        coords=np.argwhere((left!=right).any(axis=2))
        if len(coords):
            y0,x0=coords.min(axis=0)
            y1,x1=coords.max(axis=0)
            differences.append({"frame":i,"xyxy":[int(q) for q in (x0,y0,x1,y1)]})
    report={
        "primary_time_sec":50/60,
        "pose_02":comparisons,
        "pose_01_03_04_pixel_identical":[bool(np.array_equal(a[i],b[i])) for i in (28,72,126)],
        "idle_pixel_identical_to_v51":bool(np.array_equal(a[0],b[0]) and np.array_equal(a[-1],b[-1])),
        "seam_pixels_equal_for_all_samples": all(
            np.array_equal(left[329:340,195:312],right[329:340,195:312]) for left,right in zip(a,b)
        ),
        "changed_frames":differences,
    }

    panel=Image.new("RGB",(1170,410),"#f4f5f8")
    pen=ImageDraw.Draw(panel)
    font=ImageFont.truetype(FONT,16)
    pen.text((10,8),"瀬尾凪「説明02」0.83秒　袖の下の毛束先端　／　こまいろ日和 CC BY 4.0",
             fill="#182133",font=font)
    pictures=list(map(Image.fromarray,frames))
    overlays=[annotated_body(art,pic,ref,mask) for pic,mask in zip(pictures,masks)]
    box=(213,357,262,430)
    for i,(pic,label) in enumerate(zip([art,*pictures,*overlays],
                                      ["原画02","v51","v52","原画02とv51","原画02とv52"])):
        x=234*i
        pen.text((x+9,38),label,fill="#182133",font=font)
        panel.paste(pic.crop(box).resize((218,324),Image.Resampling.LANCZOS),(x+8,65))
        if i in (0,3,4):
            dx=x+8+round((239-box[0])*218/(box[2]-box[0]))
            dy=65+round((412-box[1])*324/(box[3]-box[1]))
            pen.ellipse((dx-9,dy-9,dx+9,dy+9),outline="#ed9e13",width=2)
    panel.save(output/"explain-02-hair-tip-overlay.png")
    return report


def write_video(before, after, output):
    font=ImageFont.truetype(FONT,19)
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1120x750",
         "-r","30","-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(output/"v51-v52-vts-explain.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as video:
        for a,b in zip(before,after):
            page=Image.new("RGB",(1120,750),"#182133")
            pen=ImageDraw.Draw(page)
            for j,frame in enumerate((a,b)):
                x=j*560
                pen.text((x+14,6),f"v{51+j}　全身と右袖・後ろ髪",fill="white",font=font)
                pic=Image.fromarray(frame)
                page.paste(pic.crop((90,12,749,1492)).resize((305,685)),(x+5,34))
                page.paste(pic.crop((105,357,445,783)).resize((247,310)),(x+311,149))
            pen.text((15,721),"VTube Studio「説明」　瀬尾凪 / こまいろ日和　CC BY 4.0",
                     fill="white",font=font)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the VTube Studio comparison")


def main(args):
    cv2.setNumThreads(2)
    args.output.mkdir(parents=True,exist_ok=True)
    result={"core":measure(args.core,args.output)}
    if args.v51 is not None and args.v52 is not None:
        before,old=read_vts(args.v51)
        after,new=read_vts(args.v52)
        if old["sole_positions"]!=new["sole_positions"]:
            raise ValueError("The VTube Studio captures differ in position or scale")
        result["vtube_studio"]={"v51":old,"v52":new,"capture_fps":30}
        write_video(align_before(before,after),after,args.output)
    (args.output/"verification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--v51",type=Path)
    parser.add_argument("--v52",type=Path)
    main(parser.parse_args())
