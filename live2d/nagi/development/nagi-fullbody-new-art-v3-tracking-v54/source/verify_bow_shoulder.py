"""Check the v54 bow fit at two source poses and through the full motion."""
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

DETAIL = (340, 172, 456, 332)
SHOULDER = (378, 224, 434, 298)
CHECKS = ((26, "bow-01", "お礼01"), (48, "bow-02", "お礼02"))


def contour(mask):
    x0, y0, x1, y1 = SHOULDER
    fragment = mask[y0:y1, x0:x1]
    return x1 - 1 - np.argmax(fragment[:, ::-1], axis=1)


def video(out, pictures):
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", "1280x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
               "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for i, pair in enumerate(zip(*pictures, strict=True)):
            page = Image.new("RGB", (1280, 720), BG)
            draw = ImageDraw.Draw(page)
            draw_label(draw, (17, 8), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for j, picture in enumerate(pair):
                x = 12 + j * 640
                draw_label(draw, (x + 3, 40), ("v53 修正前", "v54 修正後")[j], 19)
                page.paste(box_crop(picture, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 311, 112), "画面右の肩・上腕袖")
                page.paste(box_crop(picture, DETAIL, 380), (x + 310, 145))
            draw_label(draw, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (53, 54)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    assert rows == motion_rows(runtimes[1], "bow")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-shoulder")
              for runtime, v in zip(runtimes, versions, strict=True)]
    pixels_before, pixels_after = frames
    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    overviews, results = [], []
    for i, key, label in CHECKS:
        art, alpha = body_image(key)
        reference = exterior(alpha)
        item = {"time": round(i / FPS, 3), "art": key}
        for v, clip, images in zip(versions, frames, pictures, strict=True):
            mask = exterior(model_mask(clip[i]))
            difference = contour(mask) - contour(reference)
            item[v] = {"outline": pair_measures(reference, mask, SHOULDER),
                       "outer_x_max_positive_px": int(difference.max()),
                       "outer_x_mean_absolute_px": round(float(np.abs(difference).mean()), 2)}
            overviews.append((f"{i/FPS:.3f}秒　{label}とv{v}",
                              (art, images[i], annotated_body(art, images[i], reference, mask))))
        results.append(item)

    before, after = [metrics(clip) for clip in frames]
    max_cloth_delta = int(np.max(np.abs(np.asarray(before["hem_y"]) - after["hem_y"])))
    max_sole_delta = float(np.max(np.abs(np.asarray(before["sole_xy"]) - after["sole_xy"])))
    stripes_match = before["stripe_bright_x_counts"] == after["stripe_bright_x_counts"]
    lower_pixels_match = all(np.array_equal(a[331:], b[331:]) for a, b in zip(*frames, strict=True))
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    audit = {"fps": FPS, "samples": len(rows), "comparisons": results,
             "max_hem_y_delta_px": max_cloth_delta, "max_sole_xy_delta_px": max_sole_delta,
             "stripe_counts_match_all_frames": stripes_match,
             "pixels_match_below_y331_in_all_frames": lower_pixels_match,
             "idle_return_frame_v54": after["idle_return_frame"],
             "idle_pixels_match": bool(np.array_equal(pixels_before[0], pixels_after[0])),
             "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, ensure_ascii=False))
    if max_cloth_delta or max_sole_delta or not stripes_match:
        raise RuntimeError("The bow changed a protected measurement")
    sheet(overviews, DETAIL, 263, 1, "「お礼」右肩・上腕袖の原画比較",
          args.output / "original-overlay.jpg", "原画 / モデル / 輪郭の重ね合わせ　青緑＝原画側　朱＝モデル側")
    video(args.output / "v53-v54-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
