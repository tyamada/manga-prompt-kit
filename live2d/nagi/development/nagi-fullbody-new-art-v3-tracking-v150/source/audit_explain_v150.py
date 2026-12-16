"""Compare the standalone Explain motion with its six registered reference drawings."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(DEV / "nagi-fullbody-new-art-v3-tracking-v109/art-comparison/source"),
    str(DEV / "nagi-fullbody-new-art-v3-tracking-v86/source"),
]
from compare import annotated_body, body_image, exterior, font, foot, mask, stat
from verify_v86 import previous

FPS = 30
UPPER = (99, 166, 440, 474)
FULL = (40, 29, 615, 936)
BOXES = {
    "arm": (82, 188, 292, 446),
    "hair_collar": (230, 160, 435, 446),
    "skirt": (178, 376, 462, 586),
    "shoes": (215, 836, 429, 936),
}
POSES = {0: "idle", 14: "explain-01", 25: "explain-02", 36: "explain-03", 63: "explain-04", 84: "idle"}
SIZE = (1296, 750)
BG = "#f1f4f8"
INK = "#162438"


def render(runtime, work, classes, cubism):
    motion = json.loads((runtime / "motions/explain.motion3.json").read_text(encoding="utf-8"))
    duration = motion["Meta"]["Duration"]
    rows = []
    for frame in range(round(duration * FPS) + 1):
        parameters = {curve["Id"]: previous.preview_runtime.sample(curve, min(frame / FPS, duration))
                      for curve in motion["Curves"] if curve["Target"] == "Parameter"}
        rows.append(previous.row(ParamNagiBowEyeClose=0, **parameters))
    work.mkdir(parents=True, exist_ok=True)
    return previous.preview_runtime.render(runtime, rows, work, classes, cubism, "v150-explain-audit")


def draw(im, xy, caption, size=19):
    ImageDraw.Draw(im).text(xy, caption, font=font(size), fill=INK)


def fitted(canvas, image, bounds, crop):
    x, y, w, h = bounds
    tile = image.crop(crop)
    scale = min(w / tile.width, h / tile.height)
    tile = tile.resize((round(scale * tile.width), round(scale * tile.height)), Image.Resampling.LANCZOS)
    canvas.paste(tile, (x + (w - tile.width)//2, y + (h - tile.height)//2))


def refs_at(registration):
    refs = {}
    for frame, art in POSES.items():
        label = "待機原画" if art == "idle" else "原画v3 説明" + art[-2:]
        refs[frame] = [(label, body_image(art)[0])]
    for frame in (23, 36):
        with Image.open(registration / f"explain-{frame:03}-registered.png") as image:
            refs.setdefault(frame, []).append(("時刻指定原画", image.convert("RGB")))
    return refs


def outline(art, model):
    return annotated_body(art, model, exterior(mask(art)), exterior(mask(model)))


def panel(f, model, ref_frame, label, art):
    canvas = Image.new("RGB", SIZE, BG)
    draw(canvas, (18, 8), f"瀬尾凪「説明」 v150  |  {f/FPS:.3f}秒  F{f:03}", 26)
    status = "照合点" if f == ref_frame else "近い姿勢の参照"
    draw(canvas, (19, 43), f"{label}  {ref_frame/FPS:.3f}秒  |  {status}", 18)
    panels = [(art, "原画", FULL), (model, "v150 / Cubism Core", FULL), (model, "袖・手・後ろ髪", UPPER)]
    if f == ref_frame:
        panels[-1] = (outline(art, model), "輪郭の重ね合わせ（青緑 原画 / 朱 モデル）", UPPER)
    for i, (image, caption, crop) in enumerate(panels):
        x = 16 + i * 424
        draw(canvas, (x, 74), caption, 16)
        fitted(canvas, image, (x, 101, 419, 605), crop)
    draw(canvas, (18, 719), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 15)
    return canvas


def movie(path, raw, references):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{SIZE[0]}x{SIZE[1]}", "-r", str(FPS), "-i", "-", "-an",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    sequence = [
        (f, min(references, key=lambda k: abs(k-f)), None, 15 if f in (0, len(raw)-1) else 1)
        for f in range(len(raw))
    ]
    sequence.extend((f, f, n, 21) for f in sorted(references) for n in range(len(references[f])))
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for frame, ref_frame, art_index, duration in sequence:
            label, art = references[ref_frame][art_index if art_index is not None else -1]
            picture = panel(frame, Image.fromarray(raw[frame]), ref_frame, label, art)
            for _ in range(duration):
                encoder.stdin.write(picture.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def sheet(raw, references, path):
    records = [(f, label, art) for f in sorted(references) for label, art in references[f]]
    canvas = Image.new("RGB", (1236, 80+217*len(records)), BG)
    draw(canvas, (17, 10), "瀬尾凪「説明」 v150  |  照合点の袖・手・後ろ髪", 26)
    for i,(f,label,art) in enumerate(records):
        y=52+217*i
        model=Image.fromarray(raw[f])
        for j,(title,img) in enumerate(((label,art),("v150",model),("輪郭の重ね合わせ",outline(art,model)))):
            x=18+405*j
            draw(canvas, (x,y), f"{f/FPS:.3f}秒　{title}", 17)
            fitted(canvas,img,(x,y+25,392,183),UPPER)
    draw(canvas,(18,canvas.height-25),"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
    canvas.save(path,quality=95,subsampling=0)


def transitions(raw, path):
    canvas = Image.new("RGB", (1090, 910), BG)
    draw(canvas, (8, 7), "瀬尾凪「説明」 v150  |  切り替え前後のコマ", 26)
    groups = ((3,4,5,6,7), (23,24,25,26,27), (74,75,76,77,78))
    for row, frames in enumerate(groups):
        for col, frame in enumerate(frames):
            x, y = col*218+8, row*280+47
            draw(canvas,(x,y),f"{frame/FPS:.3f}秒 / F{frame:03}",17)
            fitted(canvas,Image.fromarray(raw[frame]),(x,y+25,208,245),(132,173,374,468))
    draw(canvas,(8,891),"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
    canvas.save(path,quality=94,subsampling=0)


def analyze(raw, references, out):
    report = {"motion": "explain", "version": 150, "fps": FPS, "frames": len(raw),
              "start_end_match": bool(np.array_equal(raw[0], raw[-1])), "references": []}
    shoes = np.asarray([[foot(mask(f),215,321),foot(mask(f),321,430)] for f in raw])
    report["shoe_anchor_range_xy_px"] = np.ptp(shoes, axis=0).tolist()
    for f, records in references.items():
        for label, art in records:
            model = Image.fromarray(raw[f])
            regions = {k: stat(art,model,bbox) for k,bbox in BOXES.items()}
            report["references"].append({"frame":f,"time_s":round(f/FPS,3),"reference":label,"regions":regions})
    x0,y0,x1,y1 = UPPER
    seq = raw[:,y0:y1,x0:x1].astype(np.int16)
    change = np.abs(np.diff(seq,axis=0)).mean(axis=(1,2,3))
    report["largest_adjacent_upper_body_changes"] = [
        {"frame":int(i)+1,"time_s":round((int(i)+1)/FPS,3),"rgb_mae":round(float(change[i]),3)}
        for i in np.argsort(change)[-10:][::-1]
    ]
    (out/"measurements.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report


if __name__ == "__main__":
    args=argparse.ArgumentParser(description=__doc__)
    for name in ("runtime","work","classes","cubism","registration","out"):
        args.add_argument(name,type=Path)
    p=args.parse_args()
    cv2.setNumThreads(2)
    p.out.mkdir(parents=True,exist_ok=True)
    raw=render(p.runtime,p.work,p.classes,p.cubism)
    refs=refs_at(p.registration)
    result=analyze(raw,refs,p.out)
    sheet(raw,refs,p.out/"reference-overlays.jpg")
    transitions(raw,p.out/"transition-frames.jpg")
    movie(p.out/"explain-v150-art-comparison.mp4",raw,refs)
    print(len(raw), result["shoe_anchor_range_xy_px"], result["start_end_match"])
