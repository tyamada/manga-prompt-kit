"""Check the visible ear areas and preserve the bow's other features."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v60/source"))
from verify_bow_ears import (
    BG, EAR_BOXES, FACE, FPS, FULL, KEY, TRACKING, body_image, box_crop, draw_label,
    ear_components, metrics, motion_rows, previous, sheet,
)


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
                draw_label(draw, (x + 3, 40), ("v60 修正前", "v61 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 304, 117), "耳と前髪")
                page.paste(box_crop(pic, FACE, 319), (x + 303, 151))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (60, 61)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-ear-width")
              for runtime, v in zip(runtimes, versions, strict=True)]
    old, new = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(old["hem_y"]) - new["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(old["sole_xy"]) - new["sole_xy"])))
    eyes = all(np.array_equal(a[:258, 286:356], b[:258, 286:356]) for a, b in zip(*frames, strict=True))
    shoulders = all(np.array_equal(a[211:320, :263], b[211:320, :263]) and
                    np.array_equal(a[211:320, 381:], b[211:320, 381:])
                    for a, b in zip(*frames, strict=True))
    lower = all(np.array_equal(a[258:], b[258:]) for a, b in zip(*frames, strict=True))
    stripe = old["stripe_bright_x_counts"] == new["stripe_bright_x_counts"]
    art, _ = body_image("bow-03")
    data = [[ear_components(frame, box) for box in EAR_BOXES]
            for frame in (np.asarray(art), frames[0][KEY], frames[1][KEY])]
    if any(len(parts) != 1 for view in data for parts in view):
        raise RuntimeError("Each side should show one ear in the reference and both versions")
    target, before, after = [[parts[0] for parts in view] for view in data]
    movement = [round(float(np.linalg.norm(np.asarray(a["center_xy"]) - b["center_xy"])), 2)
                for a, b in zip(after, before, strict=True)]
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    report = {"fps": FPS, "samples": len(rows), "key_frame": KEY, "ear_test_boxes": EAR_BOXES,
              "bow03_ears": {"art": target, "v60": before, "v61": after},
              "ear_position_delta_from_v60_px": movement,
              "eye_pixels_match_all_frames": eyes, "outer_shoulder_pixels_match_all_frames": shoulders,
              "pixels_match_below_y258": lower, "stripe_counts_match_all_frames": stripe,
              "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
              "idle_return_frame_v61": new["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not all((eyes, shoulders, lower, stripe)):
        raise RuntimeError("A protected area of the model changed")
    if max(movement) > 1 or any(abs(a["area"] - r["area"]) > 7 for r, a in zip(target, after, strict=True)):
        raise RuntimeError("Visible ear area or position misses the reference")
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    sheet([("1.233秒　原画「お礼03」とモデルの耳", (art, pictures[0][KEY], pictures[1][KEY]))],
          FACE, 292, 1, "「お礼03」 耳の見える範囲", args.output / "bow03-ear-width.jpg",
          "原画 / v60 修正前 / v61 修正後")
    playback(args.output / "v60-v61-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
