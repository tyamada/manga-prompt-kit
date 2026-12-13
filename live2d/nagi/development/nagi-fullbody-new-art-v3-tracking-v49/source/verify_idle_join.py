"""Verify the idle join and compare v48/v49 recordings at the same camera."""
import argparse
import json
from pathlib import Path
import sys
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v48/source"))
from verify_explain_hair import align_before, read_vts, ARM, HAIR
from compare_baseline import body_image, exterior, model_mask, pair_measures, foot

FONT = "C:/Windows/Fonts/YuGothM.ttc"


def measure_core(work):
    cv2.setNumThreads(2)
    clips = [
        np.memmap(work/f"phase25-explain-v{version}.rgb", mode="r", dtype="uint8",
                  shape=(170,960,640,3))
        for version in (48,49)
    ]
    _, alpha = body_image("explain-03")
    ref = exterior(alpha)
    report={}
    for version,frames in zip((48,49),clips):
        mask=exterior(model_mask(frames[72]))
        silhouettes = [exterior(model_mask(frame)) for frame in frames]
        soles = np.array([[foot(shape,220,322), foot(shape,322,426)] for shape in silhouettes])
        y=334
        band=frames[:,y-1:y+2,210:298].astype("float32").mean(axis=3)
        peaks=(band[:,1]-(band[:,0]+band[:,2])/2).mean(axis=1)
        report[str(version)]={
            "idle_start_and_return_peak_rgb": [round(float(peaks[i]),2) for i in (0,-1)],
            "active_peak_rgb_range": [round(float(v),2) for v in (peaks[10:146].min(),peaks[10:146].max())],
            "right_arm_pose_03": pair_measures(ref,mask,ARM),
            "hair_gap_pose_03": pair_measures(ref,mask,HAIR),
            "foot_xy_drift_px": np.max(abs(soles-soles[0]),axis=0).tolist(),
            "start_and_return_match": bool(np.array_equal(frames[0],frames[-1])),
        }
    d=np.abs(clips[0][72].astype("int16")-clips[1][72])
    report["pose_03_hair_gap_max_channel_delta"] = int(d[380:427,240:255].max())
    report["pose_03_whole_frame_max_channel_delta"] = int(d.max())
    return report


def write_playback(before, after, output):
    font=ImageFont.truetype(FONT,19)
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1120x750",
         "-r","30","-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(output/"v48-v49-vts-explain.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as video:
        for i,(a,b) in enumerate(zip(before,after)):
            page=Image.new("RGB",(1120,750),"#182133")
            pen=ImageDraw.Draw(page)
            for j,frame in enumerate((a,b)):
                x=j*560
                pen.text((x+14,6),f"v{48+j}　全身と右袖・後ろ髪",fill="white",font=font)
                pic=Image.fromarray(frame)
                page.paste(pic.crop((90,12,749,1492)).resize((305,685)),(x+5,34))
                page.paste(pic.crop((102,342,444,718)).resize((247,272)),(x+311,167))
            pen.text((15,721),"VTube Studio「説明」　瀬尾凪 / こまいろ日和　CC BY 4.0",
                     fill="white",font=font)
            video.stdin.write(page.tobytes())
            if i in (5,52,len(after)-5):
                name={5:"idle",52:"hold"}.get(i,"return")
                page.save(output/f"v48-v49-vts-{name}.png")
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the VTube Studio comparison")


def main(args):
    args.output.mkdir(parents=True,exist_ok=True)
    before, old=read_vts(args.v48)
    after, new=read_vts(args.v49)
    if old["sole_positions"] != new["sole_positions"]:
        raise ValueError("Compare both models at the same screen position and scale")
    report={"core":measure_core(args.core),
            "vtube_studio":{"v48":old,"v49":new,"capture_fps":30}}
    (args.output/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    write_playback(align_before(before,after),after,args.output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("core","v48","v49","output"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
