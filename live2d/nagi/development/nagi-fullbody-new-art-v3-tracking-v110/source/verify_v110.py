"""Check the v110 artwork against the original drawing and the v109 render."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v86/source"))
from verify_v86 import BACKGROUND, FPS, FULL, HOLD, INK, box_crop, font, previous, read
from prepare_v110 import CENTER, WEIGHT

DETAIL = (141, 254, 288, 440)
MEASURE = {"fingertips": (155, 338, 201, 374), "hair_below_elbow": (193, 363, 240, 427)}


def crop_rgb(image, box):
    x0, y0, x1, y1 = box
    return image[y0:y1, x0:x1].astype(np.int16)


def still(path, art, old, new):
    ref, before, after = map(Image.fromarray, (art, old, new))
    variants = (ref, before, Image.blend(ref, before, .5), after, Image.blend(ref, after, .5))
    size = 365
    images = [box_crop(pic, DETAIL, size) for pic in variants]
    stride = images[0].width + 10
    board = Image.new("RGB", (stride*5+14, 460), BACKGROUND)
    pen = ImageDraw.Draw(board)
    pen.text((12, 8), "瀬尾凪「説明」 0.77秒の指先とひじ下の後ろ髪", font=font(25), fill=INK)
    labels = ("時刻指定原画", "v109", "原画 × v109", "v110", "原画 × v110")
    for i, (pic, label) in enumerate(zip(images, labels, strict=True)):
        x = 12+i*stride
        pen.text((x, 49), label, font=font(17), fill=INK)
        board.paste(pic, (x, 74))
    pen.text((12, 439), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(14), fill=INK)
    board.save(path, quality=95, subsampling=0)


def transitions(path, before, after):
    frames = range(min(WEIGHT)-1, max(WEIGHT)+2)
    crop = (145, 309, 251, 428)
    height = 190
    tiles = [[box_crop(Image.fromarray(p[HOLD+k]),crop,height) for k in frames] for p in (before, after)]
    stride = tiles[0][0].width + 8
    board = Image.new("RGB", (stride*len(frames)+72, 460), BACKGROUND)
    pen = ImageDraw.Draw(board)
    pen.text((12, 6), "瀬尾凪「説明」 指先と後ろ髪のコマ送り", font=font(24), fill=INK)
    for col, frame in enumerate(frames):
        x = 66 + col*stride
        pen.text((x, 36), f"{frame/FPS:.3f}秒", font=font(15), fill=INK)
        for row in range(2):
            y = 58 + row*height
            pen.text((10, y+77), ("v109","v110")[row], font=font(16), fill=INK)
            board.paste(tiles[row][col], (x, y))
    pen.text((12, 439), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(14), fill=INK)
    board.save(path, quality=94, subsampling=0)

def playback(path, before, after):
    size = (1280, 768)
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    page = Image.new("RGB", size, BACKGROUND)
    pen = ImageDraw.Draw(page)
    title, label, small = (font(n) for n in (27, 19, 14))
    pen.text((14, 10), "瀬尾凪「説明」 全身と右腕の比較", font=title, fill=INK)
    pen.line((640, 54, 640, 719), fill="#bcc9d4")
    for x, version in ((15, "v109 修正前"), (655, "v110 修正後")):
        pen.text((x, 52), version, font=label, fill=INK)
    pen.text((15, 745), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=small, fill=INK)
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, pair in enumerate(zip(before, after, strict=True)):
            for x, pixels in zip((15, 655), pair, strict=True):
                pic = Image.fromarray(pixels)
                page.paste(box_crop(pic, FULL, 625), (x, 78))
                page.paste(box_crop(pic, DETAIL, 350), (x + 324, 158))
            phase = ("動作前" if i < HOLD else "待機復帰" if i >= len(before)-HOLD
                     else f"{(i-HOLD)/FPS:.2f}秒")
            pen.rectangle((1130, 727, 1279, 767), fill=BACKGROUND)
            pen.text((1258, 745), phase, anchor="ra", font=small, fill=INK)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the comparison")


def verify(audit, artwork, runtime, work, classes, cubism):
    output = ROOT / "preview"
    output.mkdir(parents=True, exist_ok=True)
    motion = read(runtime / "motions/explain.motion3.json")
    index = read(audit / "frame-index.json")["explain"]
    start, count = index["start"], index["count"]
    old = np.memmap(audit / "v109-art-audit.rgb", mode="r", dtype=np.uint8).reshape(-1,960,640,3)
    before = old[start-HOLD:start+count+HOLD]
    sample = previous.preview_runtime.sample
    idle = previous.row(ParamNagiBowEyeClose=0)
    rows = [idle] * HOLD
    for i in range(count):
        values = {"ParamNagiBowEyeClose": 0}
        values.update({c["Id"]: sample(c, min(i/FPS, motion["Meta"]["Duration"])) for c in motion["Curves"]})
        rows.append(previous.row(**values))
    rows += [idle] * HOLD
    after = previous.preview_runtime.render(runtime, rows, work, classes, cubism, "v110-explain")
    changes = []
    background_delta = 0
    for i, (a, b) in enumerate(zip(before, after, strict=True)):
        delta = np.max(np.abs(a.astype(np.int16) - b), axis=2)
        y, x = np.where(delta > 1)
        if x.size:
            changes.append({"frame": i-HOLD, "time_s": round((i-HOLD)/FPS, 4), "pixels": int(x.size),
                            "bounds": [int(x.min()), int(y.min()), int(x.max()+1), int(y.max()+1)]})
        background_delta = max(background_delta, int(delta[820:].max()))
    idle_match = all(np.array_equal(before[0], after[i]) for i in (0,HOLD,-HOLD-1,-1))
    art = np.asarray(Image.open(artwork).convert("RGB"))
    measurements = {}
    for key, box in MEASURE.items():
        a = crop_rgb(art, box)
        measurements[key] = [round(float(np.abs(a - crop_rgb(p[HOLD+CENTER],box)).mean()), 2)
                             for p in (before, after)]
    if {c["frame"] for c in changes} != set(WEIGHT) or not idle_match or background_delta:
        raise ValueError((changes, idle_match, background_delta))
    if any(new >= old for old, new in measurements.values()):
        raise ValueError(measurements)
    still(output / "explain-077.jpg", art, before[HOLD+CENTER], after[HOLD+CENTER])
    transitions(output / "explain-transition.jpg", before, after)
    playback(output / "v109-v110-explain.mp4", before, after)
    result = {"fps": FPS, "frames_with_idle": len(after), "idle_pixel_match": idle_match,
              "foot_region_max_rgb_delta": background_delta, "changes": changes,
              "rgb_mae_to_art_v109_v110": measurements, "measurement_boxes": MEASURE}
    (output / "verification.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(result, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("audit", "artwork", "runtime", "work", "classes", "cubism"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(args.audit, args.artwork, args.runtime, args.work, args.classes, args.cubism)
