"""Compare both versions through the full explain motion and check the other poses."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from prepare_v111 import POSES

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v86/source"))
from verify_v86 import BACKGROUND, FPS, FULL, HOLD, INK, box_crop, font, read

DETAIL = (146, 289, 270, 442)
CLOSEUP = (198, 350, 254, 432)
CHECKS = (26, 27, 29, 35, 36, 51, 54, 57)


def compare_stills(path, before, after):
    height = 195
    width = round(height*(CLOSEUP[2]-CLOSEUP[0])/(CLOSEUP[3]-CLOSEUP[1]))
    stride = width+9
    board = Image.new("RGB", (70+stride*len(CHECKS), 475), BACKGROUND)
    pen = ImageDraw.Draw(board)
    pen.text((12, 7), "瀬尾凪「説明」 ひじ下の後ろ髪", font=font(25), fill=INK)
    for col, frame in enumerate(CHECKS):
        x = 65+col*stride
        pen.text((x, 45), f"{frame/FPS:.3f}秒", font=font(15), fill=INK)
        for row, sequence in enumerate((before, after)):
            y = 65+row*height
            pen.text((8, y+84), ("v110", "v111")[row], font=font(16), fill=INK)
            board.paste(box_crop(Image.fromarray(sequence[HOLD+frame]), CLOSEUP, height), (x,y))
    pen.text((12, 456), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(13), fill=INK)
    board.save(path, quality=94, subsampling=0)


def compare_video(path, before, after):
    size = (1280, 768)
    args = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{size[0]}x{size[1]}","-r",str(FPS),"-i","-","-c:v","libx264",
            "-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
    page = Image.new("RGB", size, BACKGROUND)
    pen = ImageDraw.Draw(page)
    heading, label, small = (font(s) for s in (27, 19, 14))
    pen.text((14, 10), "瀬尾凪「説明」 全身とひじ下の後ろ髪", font=heading, fill=INK)
    pen.line((640, 54, 640, 719), fill="#bcc9d4")
    for x, version in ((15,"v110 修正前"), (655,"v111 修正後")):
        pen.text((x, 52), version, font=label, fill=INK)
    pen.text((15, 745), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=small, fill=INK)
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, pair in enumerate(zip(before,after,strict=True)):
            for x, rgb in zip((15,655),pair,strict=True):
                image = Image.fromarray(rgb)
                page.paste(box_crop(image,FULL,625),(x,78))
                page.paste(box_crop(image,DETAIL,350),(x+324,158))
            phase = ("動作前" if i<HOLD else "待機復帰" if i>=len(before)-HOLD
                     else f"{(i-HOLD)/FPS:.2f}秒")
            pen.rectangle((1130,727,1279,767),fill=BACKGROUND)
            pen.text((1258,745),phase,anchor="ra",font=small,fill=INK)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the comparison")


def verify(old, new):
    index = read(old/"frame-index.json")
    if index != read(new/"frame-index.json"):
        raise ValueError("The render sequences use different timing.")
    a, b = [np.memmap(p/"v109-art-audit.rgb", mode="r", dtype=np.uint8).reshape(-1,960,640,3)
            for p in (old, new)]
    assert len(a) == len(b)
    start,count = (index["explain"][key] for key in ("start","count"))
    before,after = [frames[start-HOLD:start+count+HOLD] for frames in (a,b)]
    changed=[]
    for k,(old_frame,new_frame) in enumerate(zip(a,b,strict=True)):
        ys,xs = np.where(np.any(old_frame!=new_frame,axis=2))
        if not len(xs):
            continue
        frame = k-start
        if frame not in POSES or xs.min()<211 or xs.max()>235 or ys.min()<386 or ys.max()>404:
            raise ValueError((frame,xs.min(),xs.max(),ys.min(),ys.max()))
        changed.append({"frame":frame,"seconds":round(frame/FPS,4),"pixels":int(len(xs)),
                        "bounds":[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]})
    if {c["frame"] for c in changed} != set(POSES):
        raise ValueError(changed)
    # Count dark pixels in the protruding section just left of the smooth edge.
    spikes = [[int(np.count_nonzero(s[k+HOLD,392:397,217:225,0] < 125)) for k in (27,29,34,51,54)]
              for s in (before,after)]
    if not all(current<prior for prior,current in zip(*spikes,strict=True)):
        raise ValueError(spikes)
    dest = ROOT/"preview"
    dest.mkdir(exist_ok=True)
    compare_stills(dest/"explain-rear-hair.jpg",before,after)
    compare_video(dest/"v110-v111-explain.mp4",before,after)
    report = {"fps":FPS,"total_rendered_frames":len(a),"explain_frames_with_idle":len(before),
              "changed_frames":changed,"other_frames_pixel_identical":True,"spike_test_frames":[27,29,34,51,54],
              "spike_test_dark_pixels_v110_v111":spikes,"spike_test_box":[217,392,225,397]}
    (dest/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(report,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v110_render",type=Path)
    parser.add_argument("v111_render",type=Path)
    args = parser.parse_args()
    verify(args.v110_render,args.v111_render)
