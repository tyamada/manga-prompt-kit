"""Compare matching VTube Studio poses with separate crops for the face and rear hair."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
DEV = ROOT.parents[1]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v111/vts-check"))
from compare_vts import BG, FPS, INK, align, capture, font, part

FULL = (119, 16, 527, 812)
FACE = (283, 67, 398, 165)
HAIR = (200, 265, 324, 398)
STILLS = (0, 27, 35, 54, 57, 100)


def load_core(work):
    spec = json.loads((work / "frame-index.json").read_text())["explain"]
    buffer = np.memmap(work / "v109-art-audit.rgb", mode="r", dtype=np.uint8)
    poses = buffer.reshape(-1, 960, 640, 3)
    return poses[spec["start"]:spec["start"] + spec["count"]]


def face_and_hair(destination, takes, alignments):
    screen = Image.new("RGB", (1360, 610), BG)
    pen = ImageDraw.Draw(screen)
    pen.text((14, 8), "瀬尾凪「説明」 VTube Studioの目元とひじ下", fill=INK, font=font(25))
    for col, frame in enumerate(STILLS):
        x = 76 + 212 * col
        text = {0: "動作前", 100: "待機復帰"}.get(frame, f"約{frame/FPS:.2f}秒")
        pen.text((x, 44), text, fill=INK, font=font(17))
        for row, (frames, alignment) in enumerate(zip(takes, alignments, strict=True)):
            origin, nearest, matched, *_ = alignment
            index = matched.get(frame, nearest(origin + frame/FPS - (.30 if frame==0 else 0)))
            y = 70 + 259 * row
            pen.text((11, y+96), ("v111", "v112")[row], fill=INK, font=font(17))
            screen.paste(part(frames[index], FACE, 130), (x, y))
            screen.paste(part(frames[index], HAIR, 115), (x+15, y+132))
    pen.text((14, 588), "瀬尾凪 / こまいろ日和 / CC BY 4.0", fill=INK, font=font(14))
    screen.save(destination, quality=95, subsampling=0)


def video(destination, takes, alignments):
    width, height = 1280, 788
    screen = Image.new("RGB", (width, height), BG)
    pen = ImageDraw.Draw(screen)
    pen.text((14, 9), "瀬尾凪「説明」 VTube Studio　カメラ入力なし", fill=INK, font=font(26))
    pen.line((640, 47, 640, 744), fill="#bdc8d2")
    for x, version in ((12, "v111 修正前"), (652, "v112 修正後")):
        pen.text((x, 49), version, fill=INK, font=font(19))
        pen.text((x+347, 93), "目元", fill=INK, font=font(16))
        pen.text((x+347, 355), "ひじ下の後ろ髪", fill=INK, font=font(16))
    pen.text((14, 758), "瀬尾凪 / こまいろ日和 / CC BY 4.0", fill=INK, font=font(14))
    encoder = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
               "-s",f"{width}x{height}","-r",str(FPS),"-i","-","-an","-c:v","libx264",
               "-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(destination)]
    with subprocess.Popen(encoder, stdin=subprocess.PIPE) as output:
        for frame in range(-12, 108):
            for x, frames, alignment in zip((12,652),takes,alignments,strict=True):
                origin, nearest, *_ = alignment
                image = frames[nearest(origin + frame/FPS)]
                screen.paste(part(image, FULL, 653), (x, 76))
                screen.paste(part(image, FACE, 222), (x+347, 119))
                screen.paste(part(image, HAIR, 254), (x+347, 380))
            pen.rectangle((1110, 748, 1277, 785), fill=BG)
            text = "動作前" if frame<0 else "待機復帰" if frame>84 else f"約{frame/FPS:.2f}秒"
            pen.text((1257, 759), text, anchor="ra", fill=INK, font=font(14))
            output.stdin.write(screen.tobytes())
        output.stdin.close()
        if output.wait():
            raise RuntimeError("The comparison could not be encoded")


def main(before, after, core):
    poses = load_core(core)
    captured = [capture(p) for p in (before, after)]
    alignments = [align(*take, poses) for take in captured]
    if alignments[0][3] != alignments[1][3]:
        raise ValueError("The framing differs.")
    takes = [frames for _, frames in captured]
    face_and_hair(ROOT / "eyes-and-hair.jpg", takes, alignments)
    video(ROOT / "v111-v112-camera-off-explain.mp4", takes, alignments)
    record = ROOT / "verification.json"
    report = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    for version, alignment, (times, _) in zip(("v111","v112"),alignments,captured,strict=True):
        origin, _, matched, bounds, peak, tail = alignment
        report[version] = {"motion_zero_s_approx": round(origin,4), "framing_xyxy": bounds,
                           "arm_pose_peak_delta": peak, "arm_pose_after_return_delta": tail,
                           "capture_time_s": {str(k): round(float(times[i]),4) for k,i in matched.items()}}
    record.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "core"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    main(args.before,args.after,args.core)
