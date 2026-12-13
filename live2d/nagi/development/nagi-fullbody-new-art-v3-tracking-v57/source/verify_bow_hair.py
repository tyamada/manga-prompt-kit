"""Verify the v57 hair-tip and return shading against v56 in one camera."""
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

TIP = (212, 347, 252, 419)
SIDE = (199, 208, 275, 429)
TORSO = (198, 205, 444, 418)
CHECKS = (128, 130, 132, 134, 136)
PRESERVE = (0, 26, 48, 62, 74, 104, 140, 160)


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
                draw_label(draw, (x + 3, 40), ("v56 修正前", "v57 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 299, 113), "袖・後ろ髪")
                page.paste(box_crop(pic, TORSO, 340), (x + 298, 146))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def return_sheet(path, pictures):
    panel = Image.new("RGB", (1480, 650), BG)
    draw = ImageDraw.Draw(panel)
    draw_label(draw, (14, 7), "「お礼」 袖と後ろ髪の陰影", 24)
    for col, i in enumerate(CHECKS):
        x = 10 + 294 * col
        draw_label(draw, (x, 43), f"{i/FPS:.3f}秒")
        for j, picture in enumerate((pictures[0][i], pictures[1][i])):
            y = 74 + j * 281
            draw_label(draw, (x, y), ("v56 修正前", "v57 修正後")[j])
            panel.paste(box_crop(picture, TORSO, 231), (x, y + 23))
    draw_label(draw, (14, 627), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 14)
    panel.save(path, quality=94, subsampling=0)


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (56, 57)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-hair")
              for runtime, v in zip(runtimes, versions, strict=True)]
    before, after = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(before["hem_y"]) - after["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(before["sole_xy"]) - after["sole_xy"])))
    preserved = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    eye_pixels_match = all(np.array_equal(a[:245, 274:367], b[:245, 274:367])
                           for a, b in zip(*frames, strict=True))
    lower_match = all(np.array_equal(a[465:], b[465:]) for a, b in zip(*frames, strict=True))
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    seam = {y: [max(m["stripe_bright_x_counts"][y]) for m in (before, after)] for y in (334, 605)}
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    art, mask = body_image("bow-04")
    scores, tiles = {}, []
    for v, clip, pics in zip(versions, frames, pictures, strict=True):
        actual = model_mask(clip[116])
        scores[v] = pair_measures(mask, actual, TIP)
        tiles.append((f"1.933秒　原画「お礼04」とv{v}",
                      (art, pics[116], annotated_body(art, pics[116], mask, actual))))
    report = {"fps": FPS, "samples": len(rows), "bow04_hair_roi": TIP, "bow04_hair_metrics": scores,
              "eye_crop_matches_all_frames": eye_pixels_match, "unchanged_pixel_samples": preserved,
              "stripe_max_counts_before_after": seam, "pixels_match_below_y465": lower_match,
              "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
              "idle_return_frame_v57": after["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not all(preserved.values()) or not eye_pixels_match or not lower_match:
        raise RuntimeError("A protected area or pose changed")
    if seam[334][1] > 30 or seam[605][0] != seam[605][1]:
        raise RuntimeError("A horizontal bright band needs inspection")
    sheet(tiles, SIDE, 315, 1, "「お礼04」 袖脇の後ろ髪",
          args.output / "bow04-hair-overlay.jpg", "原画 / モデル / 重ね合わせ")
    return_sheet(args.output / "return-shading.jpg", pictures)
    playback(args.output / "v56-v57-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
