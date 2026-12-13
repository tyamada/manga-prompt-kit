"""Check the bow transition drawings and protected geometry through v55."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v53/source"))
from verify_bow_join import BG, FPS, FULL, TRACKING, box_crop, draw_label, metrics, motion_rows, previous
from compare_bow_art import body_image

DETAIL = (221, 129, 427, 312)
CHECKS = ((62, 2, 3), (104, 3, 4))
PRESERVE = (0, 26, 48, 74, 116, 140, 160)


def artwork_comparison(path, pictures):
    panel = Image.new("RGB", (1280, 660), BG)
    draw = ImageDraw.Draw(panel)
    draw_label(draw, (14, 7), "「お礼」襟・肩・前髪の線と陰影", 23)
    for row, (i, first, last) in enumerate(CHECKS):
        y = 44 + row * 297
        draw_label(draw, (13, y), f"{i / FPS:.3f}秒", 18)
        inputs = ((f"原画 お礼{first:02}", body_image(f"bow-{first:02}")[0]),
                  ("v54 修正前", pictures[0][i]), ("v55 修正後", pictures[1][i]),
                  (f"原画 お礼{last:02}", body_image(f"bow-{last:02}")[0]))
        for j, (label, picture) in enumerate(inputs):
            x = 16 + j * 320
            draw_label(draw, (x, y + 27), label)
            panel.paste(box_crop(picture, DETAIL, 225), (x, y + 52))
    draw_label(draw, (15, 639), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
    panel.save(path, quality=94, subsampling=0)


def video(out, pictures):
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", "1440x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
               "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for i, pair in enumerate(zip(*pictures, strict=True)):
            page = Image.new("RGB", (1440, 720), BG)
            draw = ImageDraw.Draw(page)
            draw_label(draw, (17, 8), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for j, picture in enumerate(pair):
                x = 12 + j * 720
                draw_label(draw, (x + 3, 40), ("v54 修正前", "v55 修正後")[j], 19)
                page.paste(box_crop(picture, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 301, 118), "襟・肩・前髪")
                page.paste(box_crop(picture, DETAIL, 348), (x + 300, 149))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (54, 55)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    if rows != motion_rows(runtimes[1], "bow"):
        raise ValueError("Bow motion curve changed")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-lines")
              for runtime, v in zip(runtimes, versions, strict=True)]
    before, after = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(before["hem_y"]) - after["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(before["sole_xy"]) - after["sole_xy"])))
    untouched = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    stripes_match = before["stripe_bright_x_counts"] == after["stripe_bright_x_counts"]
    lower_match = all(np.array_equal(a[331:], b[331:]) for a, b in zip(*frames, strict=True))
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    if not all(i in changed for i, _, _ in CHECKS):
        raise ValueError("Expected differences at both transition poses")
    runs = [[i, i] for i in changed if i - 1 not in changed]
    for run in runs:
        while run[1] + 1 in changed:
            run[1] += 1
    audit = {"fps": FPS, "samples": len(rows),
             "reference_frames": [{"frame": i, "reference": [first, last]} for i, first, last in CHECKS],
             "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
             "stripe_counts_match_all_frames": stripes_match,
             "pixels_match_below_y331_in_all_frames": lower_match,
             "idle_return_frame_v55": after["idle_return_frame"],
             "unchanged_pixel_samples": untouched,
             "changed_frame_runs": runs}
    (args.output / "verification.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit))
    if max_hem or max_sole or not all(untouched.values()) or not stripes_match:
        raise RuntimeError("The bow changed a protected measurement")
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    artwork_comparison(args.output / "original-comparison.jpg", pictures)
    video(args.output / "v54-v55-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
