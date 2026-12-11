"""Compare the shipped bow motion with the revised pose artwork in one camera."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT.parent / "nagi-fullbody-new-art-v1"
ART = ROOT.parent / "nagi-fullbody-new-art-v3" / "art"
sys.path.insert(0, str(RUNTIME / "source"))
from preview_runtime import render, sample

BG = (244, 245, 248)
INK = (29, 38, 55)
FPS = 60
PIN_TIMES = (0, .43, .80, 1.24, 1.93, 2.37, 2.50, 2.66)
POSES = ("idle", "bow-01", "bow-02", "bow-03", "bow-04", "idle")
DETAILS = ((34, 1), (60, 2), (101, 3), (104, 3), (128, 4))
CROP = (170, 35, 470, 476)


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc", size)


def art_frame(name):
    image = Image.open(ART / (name + ".png")).convert("RGBA")
    image = image.resize((600, 960), Image.Resampling.LANCZOS)
    base = Image.new("RGB", (640, 960), BG)
    base.paste(image, (20, 0), image)
    return base


def name_for(index):
    return "待機" if index in (0, 5) else f"お礼{index:02d}"


def display_label(draw, x, y, message, size=19):
    draw.text((x, y), message, font=font(size), fill=INK)


def compare_keys(preview, key_images, art):
    panel = Image.new("RGB", (1400, 912), BG)
    draw = ImageDraw.Draw(panel)
    display_label(draw, 18, 6, "「お礼」v1の決め姿勢と原画v3　上段＝原画　下段＝Cubism Core", 23)
    for index in range(5):
        x = index * 280
        display_label(draw, x + 14, 39, f"{PIN_TIMES[index]:.2f}秒　{name_for(index)}")
        for y, image in ((66, art[index]), (485, key_images[index])):
            panel.paste(image.crop((70, 0, 570, 960)).resize((216, 414), Image.Resampling.LANCZOS), (x + 32, y))
    panel.save(preview / "bow-key-poses.png")


def compare_transitions(preview, frames, art):
    panel = Image.new("RGB", (1500, 1395), BG)
    draw = ImageDraw.Draw(panel)
    display_label(draw, 16, 6, "「お礼」v1の途中姿勢　上段・下段＝前後の原画v3　中段＝Cubism Core", 23)
    for col, (frame, before) in enumerate(DETAILS):
        x = col * 300
        label = f"{frame/FPS:.3f}秒　{name_for(before)} → {name_for(before+1)}"
        display_label(draw, x + 7, 42, label, 16)
        for row, image in enumerate((art[before], Image.fromarray(frames[frame]), art[before+1])):
            panel.paste(image.crop(CROP), (x, 72 + row * 441))
    panel.save(preview / "bow-transition-details.png")


def bounds(image, left, right, top=0):
    array = np.asarray(image).astype(np.int16)
    fg = np.max(np.abs(array[top:, left:right] - BG), axis=2) > 22
    y, x = np.where(fg)
    return [int(x.min()+left), int(y.min()+top), int(x.max()+left), int(y.max()+top)]


def skirt_hem_y(image):
    region = np.asarray(image)[540:680, 267:373].astype(np.int16)
    skin = (region[:, :, 0] > 140) & (region[:, :, 0] - region[:, :, 2] > 24)
    return int(np.flatnonzero(skin.sum(axis=1) >= 40)[0] + 540)


def render_video(preview, frames, art, times, values):
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
               "-pixel_format", "rgb24", "-video_size", "1440x768", "-framerate", str(FPS),
               "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", str(preview / "bow-art-comparison.mp4")]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for frame, time, pose in zip(frames, times, values):
            # Keep the left panel a single reference drawing throughout.
            nearest = max(0, min(5, round(pose) - 10))
            core = Image.fromarray(frame)
            sheet = Image.new("RGB", (1440, 768), BG)
            draw = ImageDraw.Draw(sheet)
            display_label(draw, 18, 5, f"瀬尾凪「お礼」　{time:.3f}秒　｜　原画v3と現行モーション")
            for index, (title, image) in enumerate(((f"基準原画　{name_for(nearest)}", art[nearest]),
                                                      ("現行v1　Cubism Core", core))):
                x = index * 720
                display_label(draw, x + 17, 36, title)
                full = image.crop((58, 0, 582, 960)).resize((371, 680), Image.Resampling.LANCZOS)
                upper = image.crop(CROP).resize((320, 470), Image.Resampling.LANCZOS)
                sheet.paste(full, (x + 4, 63))
                sheet.paste(upper, (x + 385, 124))
            draw.line((719, 36, 719, 745), fill=(177, 184, 200), width=2)
            display_label(draw, 18, 745, "瀬尾凪 / こまいろ日和 / CC BY 4.0", 14)
            process.stdin.write(sheet.tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg export failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("javac", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    preview = ROOT / "preview"
    preview.mkdir(exist_ok=True)
    runtime = RUNTIME / "runtime" / RUNTIME.name
    motion = json.loads((runtime / "bow.motion3.json").read_text(encoding="utf-8"))
    duration = motion["Meta"]["Duration"]
    times = [i/FPS for i in range(math.ceil(duration*FPS))] + [duration]
    all_times = times + list(PIN_TIMES)
    values = [sample(motion["Curves"][0], time) for time in all_times]
    subprocess.run([str(args.javac), "--release", "17", "-cp",
                    str(args.cubism / "lib/Live2DCubismCore.jar"), "-d", str(work),
                    str(RUNTIME / "source/RenderComparison.java")], check=True)
    frames = render(runtime, [{"ParamNagiArtPose": value} for value in values],
                    work, work, args.cubism, "bow")
    art = [art_frame(name) for name in POSES]
    keys = [Image.fromarray(frame) for frame in frames[len(times):]]
    compare_keys(preview, keys, art)
    compare_transitions(preview, frames, art)
    render_video(preview, frames[:len(times)], art, times, values)
    sole_y = [bounds(frame, 235, 405, 880)[3] for frame in frames[:len(times)]]
    report = {
        "motion_duration": duration,
        "regular_fps": FPS,
        "regular_frames": len(times)-1,
        "terminal_sample": duration,
        "restored_at_2_50": bool(np.array_equal(keys[0], keys[-2])),
        "terminal_matches_idle": bool(np.array_equal(keys[0], keys[-1])),
        "sole_y_range": [min(sole_y), max(sole_y)],
        "pins": [{"time": time, "art": POSES[min(index,5)],
                  "head_top_y": bounds(keys[index], 235, 405)[1],
                  "art_head_top_y": bounds(art[min(index,5)], 235, 405)[1],
                  "skirt_hem_y": skirt_hem_y(keys[index]),
                  "art_skirt_hem_y": skirt_hem_y(art[min(index,5)])}
                 for index, time in enumerate(PIN_TIMES)],
        "frames": [{"time": time, "pose": value}
                   for time, value in zip(times, values)],
    }
    (preview / "bow-comparison.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
