"""Check the idle hair gap and preserve the rest of the bow motion."""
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
from compare_bow_art import annotated_body, body_image, model_mask, pair_measures, sheet

DETAIL = (219, 371, 276, 475)
GAP = (229, 401, 263, 452)
PRESERVE = (10, 26, 48, 62, 70, 74, 100, 104, 116, 124, 128, 130, 136, 137)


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
                draw_label(draw, (x + 3, 40), ("v65 修正前", "v66 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 310, 107), "画面左の袖脇・毛先")
                page.paste(box_crop(pic, DETAIL, 433), (x + 309, 140))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (65, 66)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-idle-gap")
              for runtime, v in zip(runtimes, versions, strict=True)]
    old, new = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(old["hem_y"]) - new["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(old["sole_xy"]) - new["sole_xy"])))
    unchanged = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    stripe = old["stripe_bright_x_counts"] == new["stripe_bright_x_counts"]
    changed, limits = [], []
    for i, (a, b) in enumerate(zip(*frames, strict=True)):
        y, x = np.where(np.any(a != b, axis=2))
        if x.size:
            changed.append(i)
            limits.append((x.min(), y.min(), x.max(), y.max()))
    bounds = [int(min(row[0] for row in limits)), int(min(row[1] for row in limits)),
              int(max(row[2] for row in limits)), int(max(row[3] for row in limits))]
    art, reference = body_image("idle")
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    scores, tiles = {}, []
    for v, clip, pics in zip(versions, frames, pictures, strict=True):
        actual = model_mask(clip[0])
        scores[v] = pair_measures(reference, actual, GAP)
        tiles.append((f"共通待機　原画とv{v}",
                       (art, pics[0], annotated_body(art, pics[0], reference, actual))))
    report = {"fps": FPS, "samples": len(rows), "idle_gap_roi": GAP, "idle_gap_metrics": scores,
              "unchanged_pixel_samples": unchanged, "changed_frames": changed, "changed_pixel_bounds": bounds,
              "stripe_counts_match": stripe, "max_hem_y_delta_px": max_hem,
              "max_sole_xy_delta_px": max_sole, "idle_return_frame_v66": new["idle_return_frame"]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not all(unchanged.values()) or not stripe:
        raise RuntimeError("A protected pose or measurement changed")
    if not all(i < 10 or i >= 138 for i in changed) or bounds[1] < 402 or bounds[3] > 461:
        raise RuntimeError("A change escaped the idle/return repair")
    if scores[66]["edge_mean_px"] >= scores[65]["edge_mean_px"]:
        raise RuntimeError("The gap did not get closer to the idle art")
    sheet(tiles, DETAIL, 287, 1, "待機　袖脇のすき間",
          args.output / "idle-gap-overlay.jpg", "原画 / モデル / 重ね合わせ")
    playback(args.output / "v65-v66-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
