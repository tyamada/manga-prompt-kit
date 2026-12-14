"""Compare the v59 left bow shoulder with drawings 01 and 02."""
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

DETAIL = (202, 178, 302, 330)
SHOULDER = (225, 221, 270, 300)
CHECKS = ((26, "bow-01", "お礼01"), (48, "bow-02", "お礼02"))


def playback(path, pictures):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1280x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i, pair in enumerate(zip(*pictures, strict=True)):
            page = Image.new("RGB", (1280, 720), BG)
            draw = ImageDraw.Draw(page)
            draw_label(draw, (15, 8), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for j, pic in enumerate(pair):
                x = 13 + j * 640
                draw_label(draw, (x + 3, 40), ("v58 修正前", "v59 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 310, 110), "画面左の肩・上腕袖")
                page.paste(box_crop(pic, DETAIL, 399), (x + 309, 142))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (58, 59)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-left-shoulder")
              for runtime, v in zip(runtimes, versions, strict=True)]
    old, new = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(old["hem_y"]) - new["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(old["sole_xy"]) - new["sole_xy"])))
    right_face_match = all(np.array_equal(a[:, 286:], b[:, 286:]) for a, b in zip(*frames, strict=True))
    lower_match = all(np.array_equal(a[331:], b[331:]) for a, b in zip(*frames, strict=True))
    stripe_match = old["stripe_bright_x_counts"] == new["stripe_bright_x_counts"]
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    comparisons, tiles = [], []
    for i, key, label in CHECKS:
        art, alpha = body_image(key)
        reference = exterior(alpha)
        scores = {}
        for v, clip, pics in zip(versions, frames, pictures, strict=True):
            visible = exterior(model_mask(clip[i]))
            scores[v] = pair_measures(reference, visible, SHOULDER)
            tiles.append((f"{i/FPS:.3f}秒　{label}とv{v}",
                          (art, pics[i], annotated_body(art, pics[i], reference, visible))))
        comparisons.append({"frame": i, "time_sec": i/FPS, "art": key, "metrics": scores})
    report = {"fps": FPS, "samples": len(rows), "shoulder_roi": SHOULDER, "comparisons": comparisons,
              "right_shoulder_and_eye_pixels_match": right_face_match, "pixels_match_below_y331": lower_match,
              "stripe_counts_match": stripe_match, "max_hem_y_delta_px": max_hem,
              "max_sole_xy_delta_px": max_sole, "idle_return_frame_v59": new["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not right_face_match or not lower_match or not stripe_match:
        raise RuntimeError("An unrelated part of the bow changed")
    sheet(tiles, DETAIL, 244, 1, "「お礼」左の肩と上腕袖",
          args.output / "original-overlay.jpg", "原画 / モデル / 重ね合わせ")
    playback(args.output / "v58-v59-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
