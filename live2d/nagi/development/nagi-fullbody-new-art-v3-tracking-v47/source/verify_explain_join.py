"""Measure and show the v46/v47 explanation band join at equal input values."""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import TRACKING, previous, read
from compare_explain import FPS


def render_other(runtime, args, version):
    rows = []
    for motion in ("wave", "bow", "shift"):
        data = read(runtime / "motions" / f"{motion}.motion3.json")
        duration = data["Meta"]["Duration"]
        for i in range(math.ceil(duration * 30) + 2):
            rows.append(previous.row(**{
                curve["Id"]: previous.preview_runtime.sample(curve, min(i / 30, duration))
                for curve in data["Curves"]
            }))
    return previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                          args.cubism, f"v{version}-other")


def seam_peak(frame):
    rows = frame[333:336, 210:298].astype("float32").mean(axis=2)
    return float((rows[1] - (rows[0] + rows[2]) / 2).mean())


def main(args):
    args.output.mkdir(parents=True, exist_ok=True)
    args.scratch.mkdir(parents=True, exist_ok=True)
    old, new = [
        np.memmap(args.scratch / f"phase25-explain-v{i}.rgb", mode="r", dtype="uint8",
                  shape=(170, 960, 640, 3))
        for i in (46, 47)
    ]
    stable_old, stable_new = [
        render_other(DEV / (TRACKING + str(i)) / "runtime", args, i) for i in (46, 47)
    ]
    stable_deltas = [int(np.abs(a.astype("int16") - b).max())
                     for a, b in zip(stable_old, stable_new)]
    start_delta = int(np.abs(old[0].astype("int16") - new[0]).max())
    finish_delta = int(np.abs(old[-1].astype("int16") - new[-1]).max())
    peaks = [{"time": round(i/FPS, 3), "v46": round(seam_peak(old[i]), 2),
              "v47": round(seam_peak(new[i]), 2)} for i in [28, 42, 46, 50, 60, 72, 112, 126]]
    stats = {
        "frames": len(old),
        "pixel_identical_other_motion_frames": stable_deltas.count(0),
        "max_channel_delta_in_other_motions": max(stable_deltas),
        "max_channel_delta_at_start_and_finish": [start_delta, finish_delta],
        "total_other_motion_frames": len(stable_old),
        "identical_start_and_finish_to_v46": bool(
            np.array_equal(old[0], new[0]) and np.array_equal(old[-1], new[-1])
        ),
        "section_peak_rgb_above_neighbor_average": peaks,
    }
    (args.output / "verification.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="ascii")

    font = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 17)
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "1024x692", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(args.output / "v46-v47-explain.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        for i, (a, b) in enumerate(zip(old, new)):
            board = Image.new("RGB", (1024, 692), "#182133")
            draw = ImageDraw.Draw(board)
            for side, frame in enumerate((a,b)):
                x = side * 512
                draw.text((x + 10, 7), f"v{46+side}　全身と右腕・後ろ髪", font=font, fill="white")
                pic = Image.fromarray(frame)
                board.paste(pic.crop((62,0,578,960)).resize((290,640)), (x,32))
                board.paste(pic.crop((118,213,291,448)).resize((220,299)), (x+292,128))
            draw.text((306, 672), f"{i/FPS:.2f}秒　瀬尾凪 / こまいろ日和　CC BY 4.0",
                      font=font, fill="white")
            video.stdin.write(board.tobytes())
            if i == 46:
                board.save(args.output / "v46-v47-explain-077.png")
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Failed to encode the comparison")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scratch", "classes", "cubism", "output"):
        parser.add_argument(name, type=Path)
    main(parser.parse_args())
