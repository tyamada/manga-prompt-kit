"""Compare the integrated explanation motion with the four accepted drawings."""
import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from compare_baseline import (
    DEV, TRACKING, annotated_body, body_image, exterior, foot, model_mask,
    pair_measures, previous, read, sheet,
)

FPS = 60
CHECKS = (
    ("explain-01", 28, 19, 41),
    ("explain-02", 50, 39, 62),
    ("explain-03", 72, 61, 101),
    ("explain-04", 126, 110, 144),
)
ARM = (100, 200, 268, 475)
DETAIL = (89, 163, 337, 494)


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    runtime = DEV / (TRACKING + str(args.version)) / "runtime"
    data = read(runtime / "motions/explain.motion3.json")
    duration = data["Meta"]["Duration"]
    count = round(FPS * duration) + 2
    sample = previous.preview_runtime.sample
    rows = [
        previous.row(**{
            c["Id"]: sample(c, min(i / FPS, duration)) for c in data["Curves"]
        })
        for i in range(count)
    ]
    frames = previous.preview_runtime.render(
        runtime, rows, args.scratch, args.classes, args.cubism,
        f"phase25-explain-v{args.version}",
    )
    masks = [exterior(model_mask(frame)) for frame in frames]
    fixed_tiles, nearest_tiles, filmstrip, measurements = [], [], [], []
    for name, fixed, first, last in CHECKS:
        art, alpha = body_image(name)
        alpha = exterior(alpha)
        metrics = {i: pair_measures(alpha, masks[i], ARM) for i in range(first, last + 1)}
        closest = min(metrics, key=lambda i: (metrics[i]["edge_mean_px"], abs(i - fixed)))
        for i, tiles in ((fixed, fixed_tiles), (closest, nearest_tiles)):
            picture = Image.fromarray(frames[i])
            tiles.append((f"{name}  {i/FPS:.3f}秒", (
                art, picture, annotated_body(art, picture, alpha, masks[i]),
            )))
        measurements.append({
            "reference": name, "fixed_frame": fixed, "nearest_frame": closest,
            "search_frames": [first, last], "fixed_arm": metrics[fixed],
            "nearest_arm": metrics[closest],
            "fixed_full": pair_measures(alpha, masks[fixed]),
            "nearest_full": pair_measures(alpha, masks[closest]),
        })
    for i in range(0, count, 6):
        filmstrip.append((i, Image.fromarray(frames[i])))
    canvas = Image.new("RGB", (1120, 860), "#f4f5f8")
    pen = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 14)
    pen.text((12, 9), f"瀬尾凪 v{args.version}「説明」　0.10秒ごとの右腕　こまいろ日和 / CC BY 4.0",
             font=font, fill="#182b3d")
    for j, (i, picture) in enumerate(filmstrip):
        x, y = 5 + j % 7 * 160, 37 + j // 7 * 161
        pen.text((x, y), f"{i/FPS:.2f}秒", font=font, fill="#182b3d")
        canvas.paste(picture.crop(DETAIL).resize((108, 140), Image.Resampling.LANCZOS), (x, y + 17))
    canvas.save(args.output / "right-arm-strip.jpg", quality=94, subsampling=0)
    for name, tiles in (("fixed", fixed_tiles), ("nearest", nearest_tiles)):
        sheet(tiles, DETAIL, 230, 2, f"原画v3「説明」とv{args.version}　右腕・上半身",
              args.output / f"{name}.jpg", f"原画 / v{args.version} / 輪郭の重ね合わせ")
    feet = np.array([[foot(mask, 220, 322), foot(mask, 322, 426)] for mask in masks])
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "840x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
        "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(args.output / "playback.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        for i, frame in enumerate(frames):
            board = Image.new("RGB", (840, 720), "#f4f5f8")
            draw = ImageDraw.Draw(board)
            draw.text((16, 8), f"瀬尾凪 v{args.version}「説明」　{i/FPS:.2f}秒　Cubism Core",
                      font=font, fill="#182b3d")
            draw.text((16, 694), "こまいろ日和 / CC BY 4.0", font=font, fill="#182b3d")
            picture = Image.fromarray(frame)
            board.paste(picture.crop((53, 0, 587, 960)).resize((356, 640)), (0, 36))
            board.paste(picture.crop(DETAIL).resize((442, 590)), (387, 49))
            video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Failed to encode the playback")
    report = {
        "version": args.version, "fps": FPS, "frames": count, "duration": duration,
        "arm_roi": ARM, "samples": measurements,
        "foot_xy_drift_px": np.max(abs(feet - feet[0]), axis=0).tolist(),
        "returns_to_identical_idle": bool(np.array_equal(frames[0], frames[-1])),
    }
    (args.output / "measurements.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--version", type=int, default=46)
    main(parser.parse_args())
