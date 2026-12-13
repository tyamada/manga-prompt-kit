"""Verify the bow ear correction and show the reference at the deepest pose."""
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
from compare_bow_art import body_image, sheet

FACE = (252, 133, 391, 265)
EAR_BOXES = ((266, 193, 284, 245), (360, 193, 379, 245))
KEY = 74
PROBES = (56, 62, 74, 94, 104, 112)


def ear_components(frame, box):
    x0, y0, x1, y1 = box
    rgb = frame[y0:y1, x0:x1].astype(np.int16)
    warm = (rgb[:, :, 0] > 137) & (rgb[:, :, 0] - rgb[:, :, 2] > 13) & (rgb[:, :, 1] - rgb[:, :, 2] > 0)
    _, _, stats, centers = cv2.connectedComponentsWithStats(warm.astype(np.uint8), connectivity=8)
    return [{"area": int(item[4]), "center_xy": [round(x + x0, 2), round(y + y0, 2)]}
            for item, (x, y) in zip(stats[1:], centers[1:]) if item[4] >= 4]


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
                draw_label(draw, (x + 3, 40), ("v59 修正前", "v60 修正後")[j], 19)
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
    versions = (59, 60)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-ears")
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
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    art, _ = body_image("bow-03")
    key_components = {label: [ear_components(frame, box) for box in EAR_BOXES] for label, frame in
                      (("art", np.asarray(art)), ("v59", frames[0][KEY]), ("v60", frames[1][KEY]))}
    report = {"fps": FPS, "samples": len(rows), "ear_test_boxes": EAR_BOXES,
              "bow03_ear_components": key_components,
              "eye_pixels_match_all_frames": eyes, "outer_shoulder_pixels_match_all_frames": shoulders,
              "pixels_match_below_y258": lower, "stripe_counts_match_all_frames": stripe,
              "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
              "idle_return_frame_v60": new["idle_return_frame"], "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not all((eyes, shoulders, lower, stripe)):
        raise RuntimeError("A protected area of the model changed")
    if any(len(parts) != 1 for parts in key_components["v60"]):
        raise RuntimeError("The key pose needs one connected visible ear on each side")
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    sheet([("1.233秒　原画「お礼03」とモデルの耳", (art, pictures[0][KEY], pictures[1][KEY]))],
          FACE, 292, 1, "「お礼03」 両耳の比較", args.output / "bow03-ear-comparison.jpg",
          "原画 / v59 修正前 / v60 修正後")
    panel = Image.new("RGB", (1200, 768), BG)
    draw = ImageDraw.Draw(panel)
    draw_label(draw, (15, 8), "「お礼」耳の変化", 23)
    for k, i in enumerate(PROBES):
        x, y = 14 + k % 3 * 400, 48 + k // 3 * 352
        draw_label(draw, (x, y), f"{i/FPS:.3f}秒　v59")
        draw_label(draw, (x, y + 166), f"{i/FPS:.3f}秒　v60")
        for j, picture in enumerate(pictures):
            panel.paste(box_crop(picture[i], FACE, 138), (x, y + 19 + j * 166))
    draw_label(draw, (14, 742), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 14)
    panel.save(args.output / "ear-transitions.jpg", quality=94, subsampling=0)
    playback(args.output / "v59-v60-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
