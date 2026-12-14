"""Render v85 and v86 at matched times with the registered art overlays."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

from prepare_v86 import (BG, FPS, HEIGHT, WIDTH, ROOT, OLD, HOLD, REGIONS,
                         baseline_data, previous, read, region_mask)
sys.path.insert(0, str(OLD/"source"))
from preview_motions import FULL, HEAD
from compare_baseline import box_crop
from compare_bow_art import font
from fit_turn_v86 import face_cost

INK = "#18253a"
BACKGROUND = tuple(map(int, BG))
SIZE = (1536, 890)
DETAILS = {
    "wave": ((78, 174, 344, 448), 410, "肩・袖・手"),
    "explain": ((132, 178, 356, 450), 410, "袖口・手のひら"),
    "bow": ((189, 156, 456, 548), 428, "肩・胸元・袖"),
    "shift": ((154, 285, 489, 574), 365, "袖口・手・裾"),
    "turncheck": (HEAD, 426, "顔の向き"),
}
TITLES = {"wave":"あいさつ","explain":"説明","bow":"お礼","shift":"左右の重心移動","turncheck":"顔の左右往復"}


def playback(path, a, b, title, detail):
    args = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{SIZE[0]}x{SIZE[1]}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
    page = Image.new("RGB", SIZE, BACKGROUND)
    pen = ImageDraw.Draw(page)
    heading, label, small = (font(size) for size in (30,20,15))
    pen.text((20,12),f"瀬尾凪　{title}",fill=INK,font=heading)
    detail_box, detail_height, detail_label = detail
    for x, version in ((16,"v85 修正前"),(784,"v86 修正後")):
        pen.text((x+6,58),version,font=label,fill=INK)
        pen.text((x+332,139),detail_label,font=label,fill=INK)
    pen.line((768,55,768,837),fill="#bcc9d4")
    pen.text((20,860),"瀬尾凪 / こまいろ日和 / CC BY 4.0",fill=INK,font=small)
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, images in enumerate(zip(a,b,strict=True)):
            for x, frame in zip((16,784),images,strict=True):
                picture = Image.fromarray(frame)
                page.paste(box_crop(picture,FULL,745),(x,88))
                page.paste(box_crop(picture,detail_box,detail_height),(x+332,174))
            pen.rectangle((1190,850,1522,882),fill=BACKGROUND)
            phase = ("開始前" if i < HOLD else "終了後" if i >= len(a)-HOLD
                     else f"{(i-HOLD)/FPS:.2f} 秒")
            pen.text((1516,862),phase,anchor="ra",font=small,fill=INK)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError(f"Failed to write {path.name}")


def overlap_sheet(path, items, name):
    crop = HEAD if name == "turncheck" else FULL
    height = 250 if name == "turncheck" else 345
    width = round(height*(crop[2]-crop[0])/(crop[3]-crop[1]))
    page = Image.new("RGB",(5*(width+10)+20,70+len(items)*(height+42)),BACKGROUND)
    pen = ImageDraw.Draw(page)
    headline, text, small = (font(size) for size in (24,16,13))
    pen.text((12,8),f"瀬尾凪　{TITLES[name]}　原画との重ね合わせ",fill=INK,font=headline)
    for i, label in enumerate(("位置合わせした原画","v85","原画 × v85","v86","原画 × v86")):
        pen.text((12+i*(width+10),44),label,fill=INK,font=small)
    for i,(key,art,a,b) in enumerate(items):
        y = 68+i*(height+42)
        pen.text((12,y),f"{key['time_label']} 秒",font=text,fill=INK)
        originals = Image.fromarray(art)
        old,new = [Image.fromarray(frame) for frame in (a,b)]
        panels = (originals,old,Image.blend(originals,old,.5),new,Image.blend(originals,new,.5))
        for j,panel in enumerate(panels):
            page.paste(box_crop(panel,crop,height),(12+j*(width+10),y+23))
    page.save(path,quality=94,subsampling=0)


def metric(a, b, mask):
    d = abs(a.astype(np.float32)-b).mean(axis=2)
    return round(float(np.sum(d*mask)/np.sum(mask)),4)


def verify(base, work, classes, cubism):
    cv2.setNumThreads(2)
    records, groups = baseline_data()
    output = ROOT/"preview"
    output.mkdir(parents=True,exist_ok=True)
    old = np.memmap(base/"motion-preview/v85-motion-preview.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    row = lambda **v: previous.row(**({"ParamNagiBowEyeClose":0}|v))
    rows = [row()]
    runtime = ROOT/"runtime"
    for name, (_, count) in groups.items():
        file = "TurnCheck" if name == "turncheck" else name
        motion = read(runtime/f"motions/{file}.motion3.json")
        rows += [row() for _ in range(HOLD)]
        rows += [row(**{c["Id"]: previous.preview_runtime.sample(c,min(i/FPS,motion["Meta"]["Duration"]))
                       for c in motion["Curves"]}) for i in range(count)]
        rows += [row() for _ in range(HOLD)]
    new = previous.preview_runtime.render(runtime,rows,work,classes,cubism,"v86-motion-preview")
    report = {"fps":FPS,"motions":{},"keyframes":[],"turn_fit":read(work/"turn-fit.json")}
    for name,(start,count) in groups.items():
        a,b = [frames[start-HOLD:start+count+HOLD] for frames in (old,new)]
        if np.array_equal(a,b):
            raise ValueError(f"No rendered change for {name}")
        fixed_ends = [np.array_equal(new[0],b[i]) for i in (0,HOLD,-HOLD-1,-1)]
        if not all(fixed_ends):
            raise ValueError(f"{name} did not begin and end in idle: {fixed_ends}")
        feet_delta = int(abs(a[:,820:,:,:].astype(np.int16)-b[:,820:,:,:]).max())
        if feet_delta > 1:
            raise ValueError(f"Shoe pixels changed in {name}: {feet_delta}")
        report["motions"][name] = {"frames":len(b),"same_camera":True,
                                    "starts_and_finishes_at_idle":all(fixed_ends),"shoe_max_rgb_delta":feet_delta}
        items = []
        for key in [record for record in records if record["key"]==name]:
            frame=key["frame"]
            with Image.open(work/f"{name}-{frame:03}-registered.png") as img:
                art = np.asarray(img.convert("RGB"))
            before,after = old[start+frame],new[start+frame]
            items.append((key,art,before,after))
            if name=="turncheck":
                old_error,new_error = (round(face_cost(art,m),4) for m in (before,after))
            else:
                mask = region_mask(REGIONS[name,frame])
                old_error,new_error = (metric(art,m,mask) for m in (before,after))
            report["keyframes"].append({"motion":name,"time_label":key["time_label"],
                                        "frame":frame,"v85_rgb_or_face_gray_mae":old_error,
                                        "v86_rgb_or_face_gray_mae":new_error})
        overlap_sheet(output/f"{name}-overlays.jpg",items,name)
        playback(output/f"v85-v86-{name}.mp4",a,b,TITLES[name],DETAILS[name])
    (output/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","classes","cubism"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    verify(args.base,args.work,args.classes,args.cubism)
