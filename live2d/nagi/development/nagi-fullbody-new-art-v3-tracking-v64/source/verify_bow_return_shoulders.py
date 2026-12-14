"""Compare both returning shoulders with drawing 04 and check protected features."""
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
from compare_bow_art import annotated_body, body_image, exterior, model_mask, pair_measures, sheet

DETAIL = (213, 213, 432, 311)
LEFT = (225, 241, 270, 278)
RIGHT = (374, 241, 434, 278)
KEY = 116
PRESERVE = (0, 26, 48, 62, 70, 74, 100, 104, 128, 136, 140, 160)


def playback(path, pictures):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1440x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i, pair in enumerate(zip(*pictures, strict=True)):
            page = Image.new("RGB", (1440, 720), BG)
            draw = ImageDraw.Draw(page)
            draw_label(draw, (15, 8), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for j, pic in enumerate(pair):
                x = 13 + j * 720
                draw_label(draw, (x + 3, 40), ("v63 修正前", "v64 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 299, 137), "両肩・上腕袖")
                page.paste(box_crop(pic, DETAIL, 171), (x + 298, 172))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (63, 64)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-return-shoulders")
              for runtime, v in zip(runtimes, versions, strict=True)]
    before, after = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(before["hem_y"]) - after["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(before["sole_xy"]) - after["sole_xy"])))
    unchanged = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    face = all(np.array_equal(a[:, 273:371], b[:, 273:371]) and np.array_equal(a[:225], b[:225])
               for a, b in zip(*frames, strict=True))
    hair_and_lower = all(np.array_equal(a[300:], b[300:]) for a, b in zip(*frames, strict=True))
    stripe = before["stripe_bright_x_counts"] == after["stripe_bright_x_counts"]
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    art, alpha = body_image("bow-04")
    reference = exterior(alpha)
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    panels, scores = [], {}
    for v, clip, pics in zip(versions, frames, pictures, strict=True):
        visible = exterior(model_mask(clip[KEY]))
        scores[v] = {name: pair_measures(reference, visible, box)
                     for name, box in (("screen_left", LEFT), ("screen_right", RIGHT))}
        panels.append((f"1.933秒　「お礼04」とv{v}",
                       (art, pics[KEY], annotated_body(art, pics[KEY], reference, visible))))
    report = {"fps": FPS, "samples": len(rows), "key_frame": KEY, "left_roi": LEFT, "right_roi": RIGHT,
              "bow04_shoulder_metrics": scores, "face_and_ear_pixels_match": face,
              "hair_and_lower_pixels_match_below_y300": hair_and_lower,
              "stripe_counts_match_all_frames": stripe, "unchanged_pixel_samples": unchanged,
              "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
              "idle_return_frame_v64": after["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not all(unchanged.values()) or not face or not hair_and_lower or not stripe:
        raise RuntimeError("A protected area or pose changed")
    if any(scores[64][side]["edge_mean_px"] >= scores[63][side]["edge_mean_px"]
           for side in ("screen_left", "screen_right")):
        raise RuntimeError("The shoulders did not get closer to the reference")
    sheet(panels, DETAIL, 182, 1, "「お礼04」　両肩と上腕袖",
          args.output / "bow04-shoulder-overlay.jpg", "原画 / モデル / 重ね合わせ")
    playback(args.output / "v63-v64-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
