"""Align two VTube Studio takes by arm pose and show the matching hair crops."""
import argparse
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FPS = 30
FRAME_SIZE = (680, 820)
FULL = (108, 10, 535, 812)
DETAIL = (167, 232, 324, 404)
HAIR = (228, 303, 297, 372)
PROBES = (27, 29, 35, 51, 54, 57)
FIT_FRAMES = (8, 13, 17, 22, 26, 30, 34, 52, 56, 60, 65, 70)
BG = "#f5f6f8"
INK = "#18253a"


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", size)


def bbox(image):
    y, x = np.where(image[..., 0] < 140)
    return int(x.min()), int(y.min()), int(x.max()+1), int(y.max()+1)


def cues(image):
    # Skin and the cooler fabric remain distinct over the pink VTube Studio background.
    r, g, b = np.moveaxis(image.astype(np.int16), -1, 0)
    return ((r > 146)&(r-g > 12)&(g-b > 9), (r < 215)&(b > r+3))


def arm_signature(image):
    return np.stack(cues(image[226:438:2, 170:292:2]))


def capture(path):
    reader = cv2.VideoCapture(str(path))
    times, frames = [], []
    while True:
        ok, bgr = reader.read()
        if not ok:
            break
        t = reader.get(cv2.CAP_PROP_POS_MSEC)/1000
        if t>6.2:
            break
        if t>=1.25:
            frames.append(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
            times.append(t)
    reader.release()
    if len(times)<100 or frames[0].shape[:2] != FRAME_SIZE[::-1]:
        raise ValueError(f"Could not read the complete capture: {path.name}")
    return np.asarray(times), frames


def align(times, frames, core):
    idle = bbox(frames[0])
    ref = bbox(core[0])
    scale = (idle[3]-idle[1])/(ref[3]-ref[1])
    tx = (idle[0]+idle[2]-scale*(ref[0]+ref[2]))/2
    ty = idle[1]-scale*ref[1]
    matrix = np.float32([[scale,0,tx],[0,scale,ty]])
    templates = {}
    for k in (*FIT_FRAMES,*PROBES):
        rendered=cv2.warpAffine(core[k],matrix,FRAME_SIZE,borderValue=(244,246,248))
        templates[k]=arm_signature(rendered)
    signatures = np.stack([arm_signature(f) for f in frames])
    track = np.count_nonzero(signatures!=signatures[0],axis=(1,2,3))
    active = np.flatnonzero(track>track.max()*.09)
    if track.max()<300 or not active.size or active[-1]-active[0]<50 or np.median(track[-20:])>track.max()*.04:
        raise ValueError("The arm extension and return were not both captured.")
    def nearest(t):
        return int(np.argmin(np.abs(times-t)))
    def score(origin):
        return sum(np.count_nonzero(signatures[nearest(origin+k/FPS)]!=templates[k])
                   for k in FIT_FRAMES)
    origin = min(np.arange(times[active[0]]-.55,times[active[0]]+.07,1/120),key=score)
    matched = {}
    for k in PROBES:
        nominal = origin+k/FPS
        candidates=np.flatnonzero(np.abs(times-nominal)<=.051)
        matched[k]=min(candidates,key=lambda i:(
            np.count_nonzero(signatures[i]!=templates[k]),abs(times[i]-nominal)))
    return origin, nearest, matched, idle, int(track.max()), int(np.median(track[-20:]))


def part(image, box, height):
    cut = Image.fromarray(image).crop(box)
    return cut.resize((round(height*cut.width/cut.height),height),Image.Resampling.LANCZOS)


def contact(path, takes, matches):
    h=220
    w=round(h*(HAIR[2]-HAIR[0])/(HAIR[3]-HAIR[1]))
    page=Image.new("RGB",(79+(w+9)*len(PROBES),545),BG)
    pen=ImageDraw.Draw(page)
    pen.text((10,8),"瀬尾凪「説明」 VTube Studio実機　ひじ下の後ろ髪",font=font(24),fill=INK)
    for col,k in enumerate(PROBES):
        x=70+col*(w+9)
        pen.text((x,40),f"約{k/FPS:.2f}秒",font=font(16),fill=INK)
        for i, frames in enumerate(takes):
            y=65+h*i
            pen.text((12,y+91),("v110","v111")[i],font=font(17),fill=INK)
            page.paste(part(frames[matches[i][k]],HAIR,h),(x,y))
    pen.text((12,520),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(14),fill=INK)
    page.save(path,quality=96,subsampling=0)


def playback(path, takes, alignments):
    width,height=1280,788
    page=Image.new("RGB",(width,height),BG)
    pen=ImageDraw.Draw(page)
    pen.text((14,10),"瀬尾凪「説明」 VTube Studio実機の通し比較",font=font(27),fill=INK)
    pen.line((640,52,640,745),fill="#bdc8d2")
    for x,version in ((10,"v110 修正前"),(650,"v111 修正後")):
        pen.text((x+9,49),version,font=font(19),fill=INK)
        pen.text((x+350,119),"右腕とひじ下の後ろ髪",font=font(16),fill=INK)
    pen.text((14,758),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(14),fill=INK)
    command=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{height}",
             "-r",str(FPS),"-i","-","-an","-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
             "-movflags","+faststart",str(path)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as video:
        for index in range(-13,108):
            t=index/FPS
            for x, frames, alignment in zip((10,650),takes,alignments,strict=True):
                origin,nearest,*_=alignment
                image=frames[nearest(origin+t)]
                page.paste(part(image,FULL,652),(x,76))
                page.paste(part(image,DETAIL,310),(x+348,154))
            pen.rectangle((1100,749,1275,784),fill=BG)
            pen.text((1257,760),"動作前" if index<0 else "待機に復帰" if index>84 else f"約{t:.2f}秒",
                     anchor="ra",font=font(14),fill=INK)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the comparison video.")


def main(work, core_path):
    index=json.loads((core_path/"frame-index.json").read_text(encoding="utf-8"))["explain"]
    core=np.memmap(core_path/"v109-art-audit.rgb",mode="r",dtype=np.uint8).reshape(-1,960,640,3)
    core=core[index["start"]:index["start"]+index["count"]]
    captures=[capture(work/f"v{n}-desktop.mp4") for n in (110,111)]
    alignments=[align(*item,core) for item in captures]
    if alignments[0][3]!=alignments[1][3]:
        raise ValueError("The idle framing differs between versions.")
    takes=[f for _,f in captures]
    contact(ROOT/"v110-v111-hair.jpg",takes,[a[2] for a in alignments])
    playback(ROOT/"v110-v111-vts-explain.mp4",takes,alignments)
    recorded={}
    for n,(times,frames),(origin,_,matches,idle,peak,tail) in zip((110,111),captures,alignments,strict=True):
        recorded[f"v{n}"]={"frames":len(frames),"capture_motion_zero_s":round(origin,4),
                          "idle_dark_bounds_xyxy":idle,"arm_pose_peak_delta":peak,
                          "arm_pose_after_return_delta":tail,
                          "pose_matches_capture_s":{str(k):round(float(times[i]),4) for k,i in matches.items()}}
    result={"capture_px":FRAME_SIZE,"playback_fps":FPS,"nominal_probe_s":[round(k/FPS,4) for k in PROBES],
            "alignment":"Core arm pose and recording timestamps (approximate)","takes":recorded}
    (ROOT/"verification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(result,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture_dir",type=Path)
    parser.add_argument("core_render_dir",type=Path)
    args=parser.parse_args()
    main(args.capture_dir,args.core_render_dir)
