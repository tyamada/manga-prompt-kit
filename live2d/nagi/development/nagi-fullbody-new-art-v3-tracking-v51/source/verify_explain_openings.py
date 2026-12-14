"""Compare the three explanation poses and the recorded v50/v51 playback."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v48/source"))
from verify_explain_hair import align_before, read_vts, ARM
from compare_baseline import annotated_body, body_image, exterior, model_mask, pair_measures

FONT="C:/Windows/Fonts/YuGothM.ttc"
POSES=(
    ("01",28,(210,218,260,291),(218,357,248,403)),
    ("02",50,(210,218,260,291),(219,352,254,420)),
    ("04",126,(210,218,260,291),(155,444,193,476)),
)


def verify_core(work,output):
    clips=[np.memmap(work/f"phase25-explain-v{v}.rgb",mode="r",dtype="uint8",
                    shape=(170,960,640,3)) for v in (50,51)]
    report={}
    font=ImageFont.truetype(FONT,16)
    board=Image.new("RGB",(1190,936),"#f4f5f8")
    draw=ImageDraw.Draw(board)
    draw.text((10,8),"瀬尾凪「説明」　原画01・02・04と同じ画角の比較　／　こまいろ日和 CC BY 4.0",
              font=font,fill="#182133")
    for row,(tag,index,shoulder,detail) in enumerate(POSES):
        art,alpha=body_image("explain-"+tag)
        ref=exterior(alpha)
        frames=[clip[index] for clip in clips]
        masks=[exterior(model_mask(frame)) for frame in frames]
        panels = [
            art,*map(Image.fromarray,frames),
            *[annotated_body(art,Image.fromarray(f),ref,m) for f,m in zip(frames,masks)],
        ]
        base=36+row*298
        draw.text((10,base),f"説明{tag}　{index/60:.3f}秒",font=font,fill="#182133")
        for j,(title,pic) in enumerate(zip(("原画","v50","v51","原画とv50","原画とv51"),panels)):
            x=238*j
            draw.text((x+8,base+24),title,font=font,fill="#182133")
            box=(113,197,274,483)
            board.paste(pic.crop(box).resize((133,235),Image.Resampling.LANCZOS),(x+7,base+50))
            crop=pic.crop(detail)
            height=round(90*crop.height/crop.width)
            board.paste(crop.resize((90,height),Image.Resampling.LANCZOS),(x+144,base+87))
        report[tag]={
            "timestamp_sec":round(index/60,3),
            **{str(v):{label:pair_measures(ref,mask,box)
                       for label,box in (("arm_roi",ARM),("shoulder_roi",shoulder),("opening_roi",detail))}
               for v,mask in zip((50,51),masks)},
        }
    board.save(output/"explain-01-02-04-overlay.png")
    a,b=clips
    report["pose_03_pixel_identical"]=bool(np.array_equal(a[72],b[72]))
    report["idle_before_and_after_pixel_identical_to_v50"]=bool(
        np.array_equal(a[0],b[0]) and np.array_equal(a[-1],b[-1]))
    report["old_horizontal_seam_band_pixel_identical_at_all_times"]=all(
        np.array_equal(f[329:340,195:312],g[329:340,195:312]) for f,g in zip(a,b)
    )
    return report


def write_video(before,after,output):
    font=ImageFont.truetype(FONT,19)
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1120x750",
         "-r","30","-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(output/"v50-v51-vts-explain.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as video:
        for a,b in zip(before,after):
            page=Image.new("RGB",(1120,750),"#182133")
            pen=ImageDraw.Draw(page)
            for j,frame in enumerate((a,b)):
                x=j*560
                pen.text((x+14,6),f"v{50+j}　全身と右腕・後ろ髪",fill="white",font=font)
                pic=Image.fromarray(frame)
                page.paste(pic.crop((90,12,749,1492)).resize((305,685)),(x+5,34))
                page.paste(pic.crop((102,284,457,900)).resize((247,428)),(x+311,125))
            pen.text((15,721),"VTube Studio「説明」　瀬尾凪 / こまいろ日和　CC BY 4.0",
                     fill="white",font=font)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the VTube Studio comparison")


def main(args):
    cv2.setNumThreads(2)
    args.output.mkdir(parents=True,exist_ok=True)
    result={"core":verify_core(args.core,args.output)}
    if args.v50 is not None and args.v51 is not None:
        before,old=read_vts(args.v50)
        after,new=read_vts(args.v51)
        if old["sole_positions"]!=new["sole_positions"]:
            raise ValueError("The VTube Studio capture is not at the same position and scale")
        result["vtube_studio"]={"v50":old,"v51":new,"capture_fps":30}
        write_video(align_before(before,after),after,args.output)
    (args.output/"verification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--v50",type=Path)
    parser.add_argument("--v51",type=Path)
    main(parser.parse_args())
