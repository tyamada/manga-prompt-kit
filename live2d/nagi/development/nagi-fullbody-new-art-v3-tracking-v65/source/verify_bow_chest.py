"""Check the bow chest transition against both surrounding source drawings."""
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
from compare_bow_art import body_image, exterior, model_mask

CHEST = (247, 218, 393, 393)
KEYS = (128, 130)
PRESERVE = (0, 26, 48, 62, 70, 74, 100, 104, 116, 122, 140, 160)


def comparisons(path, pictures):
    bow, _ = body_image("bow-04")
    idle, _ = body_image("idle")
    page = Image.new("RGB", (1216, 756), BG)
    draw = ImageDraw.Draw(page)
    draw_label(draw, (15, 8), "「お礼」胸元の毛束とブラウス", 23)
    for j, i in enumerate(KEYS):
        y = 48 + j * 334
        draw_label(draw, (15, y), f"{i/FPS:.3f}秒", 19)
        entries = (("原画 お礼04", bow), ("v64 修正前", pictures[0][i]),
                   ("v65 修正後", pictures[1][i]), ("待機原画", idle))
        for k, (label, pic) in enumerate(entries):
            x = 15 + k * 304
            draw_label(draw, (x, y + 28), label)
            page.paste(box_crop(pic, CHEST, 262), (x, y + 50))
    draw_label(draw, (17, 731), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
    page.save(path, quality=94, subsampling=0)


def playback(path, pictures):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1360x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i, pair in enumerate(zip(*pictures, strict=True)):
            page = Image.new("RGB", (1360, 720), BG)
            draw = ImageDraw.Draw(page)
            draw_label(draw, (15, 8), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for j, pic in enumerate(pair):
                x = 13 + j * 680
                draw_label(draw, (x + 3, 40), ("v64 修正前", "v65 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 303, 113), "胸元の毛束とブラウス")
                page.paste(box_crop(pic, CHEST, 397), (x + 302, 147))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (64, 65)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-chest")
              for runtime, v in zip(runtimes, versions, strict=True)]
    old, new = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(old["hem_y"]) - new["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(old["sole_xy"]) - new["sole_xy"])))
    preserved = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    stripe = {y: [max(m["stripe_bright_x_counts"][y]) for m in (old, new)] for y in (334, 605)}
    silhouette = all(np.array_equal(exterior(model_mask(a)), exterior(model_mask(b)))
                     for a, b in zip(*frames, strict=True))
    changed = []
    bounds = []
    for i, (before, after) in enumerate(zip(*frames, strict=True)):
        y, x = np.where(np.any(before != after, axis=2))
        if x.size:
            changed.append(i)
            bounds.append((int(x.min()), int(y.min()), int(x.max()), int(y.max())))
    bounds = [min(b[0] for b in bounds), min(b[1] for b in bounds),
              max(b[2] for b in bounds), max(b[3] for b in bounds)]
    report = {"fps": FPS, "samples": len(rows), "comparison_frames": KEYS,
              "unchanged_pixel_samples": preserved, "silhouette_matches": silhouette,
              "changed_pixel_bounds": bounds, "stripe_max_counts_before_after": stripe,
              "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
              "idle_return_frame_v65": new["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if not all(preserved.values()) or not silhouette or max_hem or max_sole:
        raise RuntimeError("A protected pose or boundary changed")
    if bounds[0] < 251 or bounds[1] < 256 or bounds[2] > 393 or bounds[3] > 373:
        raise RuntimeError("Retouch escaped the chest area")
    if not all(i in changed for i in KEYS) or stripe[334][1] > 30 or stripe[605][0] != stripe[605][1]:
        raise RuntimeError("A target frame or old seam needs inspection")
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    comparisons(args.output / "chest-comparison.jpg", pictures)
    playback(args.output / "v64-v65-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
