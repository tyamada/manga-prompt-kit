"""Compare v56's bow and test closed-eye drawables with Cubism Core."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

from prepare_bow_eyes import PARAMETER

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v53/source"))
from verify_bow_join import BG, FPS, FULL, TRACKING, box_crop, draw_label, metrics, motion_rows, previous
from compare_bow_art import body_image

DETAIL = (246, 124, 398, 281)
CLOSED_FRAME = 74
PRESERVE = (0, 26, 48, 116, 140, 160)


def eye_only(runtime, rows, args):
    params = args.scratch / "bow-eyes-only.csv"
    with params.open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(row.values() for row in rows)
    refs = json.loads(next(runtime.glob("*.model3.json")).read_text(encoding="utf-8"))["FileReferences"]
    args_list = [
        str(args.cubism / "jre/bin/java.exe"),
        "-Djava.library.path=" + str(args.cubism / "dll64"),
        "-Dlayer=(Sclera|Iris|UpperLid|LowerLid)[LR]",
        "-cp", f"{args.classes};{args.cubism / 'lib/Live2DCubismCore.jar'}", "RenderComparison",
        str(runtime / refs["Moc"]), ",".join(str(runtime / file) for file in refs["Textures"]),
        str(params), ",".join(rows[0]),
    ]
    data = subprocess.run(args_list, check=True, stdout=subprocess.PIPE).stdout
    frames = np.frombuffer(data, dtype=np.uint8).reshape(len(rows), 960, 640, 3)
    return np.count_nonzero(np.any(frames != BG, axis=-1), axis=(1, 2)).tolist()


def details(output, pictures, closure):
    panel = Image.new("RGB", (1215, 664), BG)
    draw = ImageDraw.Draw(panel)
    draw_label(draw, (16, 8), "「お礼」 原画03と目の開閉", 23)
    art, _ = body_image("bow-03")
    entries = (("原画「お礼03」", art), ("1.233秒　v55", pictures[0][CLOSED_FRAME]),
               ("1.233秒　v56　閉眼", pictures[1][CLOSED_FRAME]),
               ("1.567秒　頭を上げ始める", pictures[1][94]),
               ("1.733秒　開き途中", pictures[1][104]),
               ("1.933秒　開眼", pictures[1][116]))
    for j, (label, picture) in enumerate(entries):
        x, y = 16 + j % 3 * 405, 47 + j // 3 * 295
        draw_label(draw, (x, y), label, 17)
        panel.paste(box_crop(picture, DETAIL, 248), (x, y + 26))
    draw_label(draw, (16, 637), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
    panel.save(output / "eye-comparison.jpg", quality=94, subsampling=0)

    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1280x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output / "v55-v56-bow.mp4")]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i, pair in enumerate(zip(*pictures, strict=True)):
            page = Image.new("RGB", (1280, 720), BG)
            pen = ImageDraw.Draw(page)
            draw_label(pen, (15, 8), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for j, pic in enumerate(pair):
                x = 13 + j * 640
                draw_label(pen, (x + 3, 40), ("v55 修正前", "v56 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                page.paste(box_crop(pic, DETAIL, 288), (x + 307, 165))
            draw_label(pen, (960, 468), f"お礼の閉眼　{closure[i]:.0%}")
            draw_label(pen, (17, 690), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    versions = (55, 56)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    old, new = [motion_rows(runtime, "bow") for runtime in runtimes]
    if old != [{k: v for k, v in row.items() if k != PARAMETER} for row in new]:
        raise ValueError("Bow body motion changed")
    close = [row[PARAMETER] for row in new]
    if close[CLOSED_FRAME] != 1 or close[94] != 1 or close[116] != 0:
        raise ValueError("Eye motion does not match the bow timing")
    if any(b < a for a, b in zip(close[:CLOSED_FRAME], close[1:CLOSED_FRAME+1])):
        raise ValueError("Nonmonotonic closure")
    if any(b > a for a, b in zip(close[94:], close[95:])):
        raise ValueError("Nonmonotonic opening")

    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-eyes")
              for runtime, rows, v in zip(runtimes, (old, new), versions, strict=True)]
    old_metrics, new_metrics = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(old_metrics["hem_y"]) - new_metrics["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(old_metrics["sole_xy"]) - new_metrics["sole_xy"])))
    preserved = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    seam = old_metrics["stripe_bright_x_counts"] == new_metrics["stripe_bright_x_counts"]
    first_y, last_y, first_x, last_x = 960, 0, 640, 0
    max_diff_outside = 0
    for a, b in zip(*frames, strict=True):
        changed = np.any(a != b, axis=2)
        y, x = np.where(changed)
        if y.size:
            first_y, last_y = min(first_y, int(y.min())), max(last_y, int(y.max()))
            first_x, last_x = min(first_x, int(x.min())), max(last_x, int(x.max()))
        max_diff_outside += int(np.count_nonzero(changed[253:]))
    probes = [new[56], new[CLOSED_FRAME], dict(new[CLOSED_FRAME], ParamEyeLOpen=.38, ParamEyeROpen=.82),
              new[104], new[116]]
    visible = eye_only(runtimes[1], probes, args)
    audit = {"fps": FPS, "samples": len(new), "bow_eye_close": close,
             "unchanged_pixel_samples": preserved, "stripe_counts_match_all_frames": seam,
             "pixels_changed_at_or_below_y253": max_diff_outside,
             "changed_pixel_bounds": [first_x, first_y, last_x, last_y],
             "max_hem_y_delta_px": max_hem, "max_sole_xy_delta_px": max_sole,
             "idle_return_frame_v56": new_metrics["idle_return_frame"],
             "eye_drawable_pixels": dict(zip(
                 ("before_close", "closed", "closed_with_asymmetric_tracking", "reopening", "fully_open"),
                 visible, strict=True))}
    (args.output / "verification.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in audit.items() if k != "bow_eye_close"}))
    if visible[1] or visible[2] or not 0 < visible[3] < visible[4]:
        raise RuntimeError("Eye drawable visibility disagrees with the planned closure")
    if not all(preserved.values()) or not seam or max_hem or max_sole or max_diff_outside:
        raise RuntimeError("An unrelated part of the bow changed")
    details(args.output, [[Image.fromarray(frame) for frame in clip] for clip in frames], close)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
