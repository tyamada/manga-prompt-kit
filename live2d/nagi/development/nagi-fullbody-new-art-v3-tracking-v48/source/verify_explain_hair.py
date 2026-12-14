"""Make the v47/v48 VTube Studio playback and the 1.20 s art comparison."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import annotated_body, body_image, exterior, mask_edge, model_mask, pair_measures

FONT = "C:/Windows/Fonts/YuGothM.ttc"
FPS = 30
ARM = (100, 200, 268, 475)
HAIR = (240, 380, 255, 427)


def read_vts(path):
    cap = cv2.VideoCapture(str(path))
    activity, reference = [], None
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        arm = frame[325:850:3, 100:390:3].astype("int16")
        if reference is None:
            reference = arm
        activity.append(float((np.max(abs(arm-reference),axis=2)>22).mean()))
    cap.release()
    moving = np.flatnonzero(np.array(activity) > .05)
    if len(moving) < FPS or moving[0] < 12 or moving[-1] + 24 >= len(activity):
        raise ValueError(f"Missing motion or idle margins in {path.name}")
    # The motion's first body exposure is at 0.1667 s. Retain a quiet lead-in.
    first = int(moving[0])-17
    last = int(moving[-1])+24
    cap = cv2.VideoCapture(str(path))
    for _ in range(first):
        if not cap.grab():
            raise ValueError(f"Could not reach the first recorded frame in {path.name}")
    clip, soles = [], []
    for _ in range(first,last):
        ok, frame = cap.read()
        if not ok:
            raise ValueError(f"Incomplete capture in {path.name}")
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        clip.append(rgb)
        points = []
        for left, right in ((320,450),(450,580)):
            y,x = np.nonzero(rgb[1370:,left:right].max(axis=2) < 160)
            bottom = max(y)
            points.append((int(left+np.median(x[y>=bottom-2])), int(bottom+1370)))
        soles.append(points)
    cap.release()
    soles = np.array(soles)
    return clip, {"active_capture_frames": moving[[0,-1]].tolist(),
                  "trim_start": first, "sole_positions": soles[0].tolist(),
                  "max_sole_drift": np.max(abs(soles-soles[0]),axis=0).tolist()}



def align_before(before, after):
    # Match the hand and sleeve to the v48 capture. Exclude the edited hair.
    def features(clip):
        return np.array([f[365:842:6, 80:315:6] for f in clip], dtype="int16")

    a, b = features(before), features(after)
    costs = np.full((len(a),len(b)), np.inf)
    direction = np.full(costs.shape, -1, dtype="int8")
    for i in range(len(a)):
        for j in range(max(0,i-12), min(len(b),i+13)):
            mismatch = np.abs(a[i]-b[j]).mean()
            if i == j == 0:
                costs[i,j] = mismatch
                continue
            candidates = (costs[i-1,j-1] if i and j else np.inf,
                          costs[i-1,j]+.36 if i else np.inf,
                          costs[i,j-1]+.36 if j else np.inf)
            step = int(np.argmin(candidates))
            costs[i,j] = candidates[step] + mismatch
            direction[i,j] = step
    i,j = len(a)-1, len(b)-1
    matches = {}
    while i or j:
        matches.setdefault(j, []).append(i)
        step = direction[i,j]
        if step == 0:
            i,j = i-1,j-1
        elif step == 1:
            i -= 1
        elif step == 2:
            j -= 1
        else:
            raise ValueError("Recordings could not be aligned within twelve frames")
    matches.setdefault(0,[]).append(0)
    return [before[round(np.median(matches[j]))] for j in range(len(after))]



def write_playback(before, after, output):
    title = ImageFont.truetype(FONT, 19)
    cmd = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1120x750",
           "-r",str(FPS),"-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
           "-movflags","+faststart",str(output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as video:
        for i,(a,b) in enumerate(zip(before,after)):
            board = Image.new("RGB",(1120,750),"#182133")
            pen = ImageDraw.Draw(board)
            for j,frame in enumerate((a,b)):
                x=j*560
                pen.text((x+14,6),f"v{47+j}　全身と右腕・後ろ髪",fill="white",font=title)
                pic=Image.fromarray(frame)
                board.paste(pic.crop((90,12,749,1492)).resize((305,685)),(x+5,34))
                board.paste(pic.crop((110,359,444,730)).resize((242,269)),(x+313,171))
            pen.text((15,721),"VTube Studio「説明」　瀬尾凪 / こまいろ日和　CC BY 4.0",
                     fill="white",font=title)
            video.stdin.write(board.tobytes())
            if i==52:
                board.save(output.with_name("v47-v48-vts-hold.png"))
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the VTube Studio comparison")


def compare_core(work, output):
    frames = [np.memmap(work/f"phase25-explain-v{i}.rgb",mode="r",dtype="uint8",
                        shape=(170,960,640,3)) for i in (47,48)]
    a,alpha = body_image("explain-03")
    ref=exterior(alpha)
    m_before,m_after = [exterior(model_mask(f[72])) for f in frames]
    scores={}
    for version, mask in ((47,m_before),(48,m_after)):
        distance=cv2.distanceTransform((~mask_edge(mask)).astype("uint8"),cv2.DIST_L2,
                                       cv2.DIST_MASK_PRECISE)
        scores[str(version)]={"right_arm":pair_measures(ref,mask,ARM),
                              "hair_opening":pair_measures(ref,mask,HAIR),
                              "distance_at_old_peak_xy245_385":round(float(distance[385,245]),2)}
    width,height=246,405
    page=Image.new("RGB",(width*5,height),"#f4f5f8")
    pen=ImageDraw.Draw(page)
    font=ImageFont.truetype(FONT,16)
    pen.text((10,8),"瀬尾凪「説明」1.20秒　右ひじの下の後ろ髪　／　こまいろ日和　CC BY 4.0",
             font=font,fill="#182133")
    before,after=map(lambda f:Image.fromarray(f[72]),frames)
    views = [
        ("原画03",a),("v47",before),("v48",after),
        ("原画03とv47",annotated_body(a,before,ref,m_before)),
        ("原画03とv48",annotated_body(a,after,ref,m_after)),
    ]
    box=(202,344,267,437)
    for i,(label,pic) in enumerate(views):
        left=i*width
        pen.text((left+10,39),label,font=font,fill="#182133")
        page.paste(pic.crop(box).resize((224,320),Image.Resampling.LANCZOS),(left+10,67))
        if i in (0,3,4):
            x=left+10+round((245-box[0])*224/(box[2]-box[0]))
            y=67+round((385-box[1])*320/(box[3]-box[1]))
            pen.ellipse((x-8,y-8,x+8,y+8),outline="#f0a51a",width=2)
    page.save(output/"explain-03-hair-overlay.png")
    scores["seam_pixels_equal_for_all_samples"] = all(
        np.array_equal(a[329:340,195:312], b[329:340,195:312]) for a,b in zip(*frames)
    )
    return scores


def main(args):
    args.output.mkdir(parents=True,exist_ok=True)
    cv2.setNumThreads(2)
    result={"core":compare_core(args.work,args.output)}
    before,stats_before=read_vts(args.capture/"v47-desktop.mkv")
    after,stats_after=read_vts(args.capture/"v48-desktop.mkv")
    result["vtube_studio"]={"display_capture_fps":FPS,"v47":stats_before,"v48":stats_after}
    (args.output/"verification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    write_playback(align_before(before,after),after,args.output/"v47-v48-vts-explain.mp4")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("work","capture","output"):
        parser.add_argument(name,type=Path)
    main(parser.parse_args())
