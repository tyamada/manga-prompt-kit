"""Compare the deepest bow's screen-left hair separation with drawing 03."""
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

TIP = (212, 325, 245, 411)
DETAIL = (192, 280, 268, 428)
KEY = 74
PRESERVE = (0, 26, 48, 62, 104, 116, 128, 136, 140, 160)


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
                draw_label(draw, (x + 3, 40), ("v62 修正前", "v63 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 310, 112), "画面左の袖脇・後ろ髪")
                page.paste(box_crop(pic, DETAIL, 435), (x + 309, 147))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (62, 63)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-left-hair")
              for runtime, v in zip(runtimes, versions, strict=True)]
    before, after = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(before["hem_y"]) - after["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(before["sole_xy"]) - after["sole_xy"])))
    preserved = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    upper_match = all(np.array_equal(a[:310], b[:310]) for a, b in zip(*frames, strict=True))
    lower_match = all(np.array_equal(a[435:], b[435:]) for a, b in zip(*frames, strict=True))
    right_match = all(np.array_equal(a[:, 251:], b[:, 251:]) for a, b in zip(*frames, strict=True))
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    stripe = {y: [max(m["stripe_bright_x_counts"][y]) for m in (before, after)] for y in (334, 605)}
    art, mask = body_image("bow-03")
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    scores, panels = {}, []
    for v, clip, pics in zip(versions, frames, pictures, strict=True):
        visible = model_mask(clip[KEY])
        scores[v] = pair_measures(mask, visible, TIP)
        panels.append((f"1.233秒　「お礼03」とv{v}",
                       (art, pics[KEY], annotated_body(art, pics[KEY], mask, visible))))
    if scores[63]["edge_mean_px"] >= scores[62]["edge_mean_px"]:
        raise RuntimeError("The hair separation did not get closer to the reference")
    report = {"fps": FPS, "samples": len(rows), "bow03_hair_roi": TIP, "bow03_hair_metrics": scores,
              "pixels_match_above_y310": upper_match, "pixels_match_below_y435": lower_match, "pixels_match_right_of_x251": right_match,
              "unchanged_pixel_samples": preserved, "stripe_max_counts_before_after": stripe,
              "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
              "idle_return_frame_v63": after["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not all(preserved.values()) or not upper_match or not lower_match or not right_match:
        raise RuntimeError("A protected area or pose changed")
    if stripe[334][1] > 30 or stripe[605][0] != stripe[605][1]:
        raise RuntimeError("A horizontal bright band needs inspection")
    sheet(panels, DETAIL, 320, 1, "「お礼03」 袖脇の後ろ髪",
          args.output / "bow03-left-hair-overlay.jpg", "原画 / モデル / 重ね合わせ")
    playback(args.output / "v62-v63-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
