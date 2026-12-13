"""Compare the two repaired gaps and verify the protected lower body."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from prepare_shift_gaps import ANCHORS
from audit_shift_v66 import FPS, FULL, HANDS, draw_label, hem_measure
from compare_baseline import (
    BG, TRACKING, annotated_body, body_image, box_crop, foot, model_mask,
    pair_measures, previous, read, sheet,
)

TARGETS = ((30, "shift-01", (200, 405, 263, 525), "画面左"),
           (56, "shift-02", (359, 405, 420, 525), "画面右"))


def gap_widths(frame, centers):
    # Count fractional background coverage so a one-pixel antialiased edge
    # does not abruptly move the measured gap when it crosses a threshold.
    ys = np.arange(420, 513)
    xs = np.arange(frame.shape[1])
    mid = np.interp(ys, (408, 430, 453, 474, 493, 515), centers)
    corridor = abs(xs[None, :] - mid[:, None]) <= 5
    distance = np.max(abs(frame[420:513].astype(np.float32) - BG), axis=2)
    return (np.clip(1 - distance / 36, 0, 1) * corridor).sum(axis=1)


def playback(out, clips):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1440x840", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for index, frames in enumerate(zip(*clips, strict=True)):
            page = Image.new("RGB", (1440, 840), BG)
            pen = ImageDraw.Draw(page)
            draw_label(pen, (14, 12), f"瀬尾凪「左右の重心移動」　{index/FPS:.3f}秒", 26)
            for column, frame in enumerate(frames):
                x = column * 720 + 16
                pic = Image.fromarray(frame)
                draw_label(pen, (x, 56), ("v66 修正前", "v67 修正後")[column], 21)
                page.paste(box_crop(pic, FULL, 698), (x, 87))
                draw_label(pen, (x + 365, 263), "両袖・手とスカート脇")
                page.paste(box_crop(pic, HANDS, 209), (x + 365, 290))
                page.paste(box_crop(pic, (243, 843, 399, 931), 115), (x + 365, 590))
            draw_label(pen, (14, 807), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 15)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg export failed")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    old, new = [DEV / f"{TRACKING}{v}/runtime" for v in (66, 67)]
    files = list((old / "motions").glob("*.json"))
    if any(p.read_bytes() != (new / "motions" / p.name).read_bytes() for p in files):
        raise ValueError("An inherited motion changed")
    motion = read(old / "motions/shift.motion3.json")
    duration = motion["Meta"]["Duration"]
    sample = previous.preview_runtime.sample
    rows = [previous.row(**{c["Id"]: sample(c, min(i / FPS, duration))
                            for c in motion["Curves"]})
            for i in range(round(FPS * duration) + 1)]
    clips = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                             args.cubism, f"shift-gap-{v}")
             for v, runtime in zip((66, 67), (old, new), strict=True)]
    target_scores = {}
    for (index, source, box, side), (_, _, centers) in zip(TARGETS, ANCHORS, strict=True):
        art, ref = body_image(source)
        tiles = []
        results = {}
        x0, y0, x1, y1 = box
        band = np.s_[y0:y1, x0:x1]
        reference_widths = gap_widths(np.asarray(art), centers)
        for v, frames in zip((66, 67), clips, strict=True):
            pic = Image.fromarray(frames[index])
            mask = model_mask(frames[index])
            results[v] = pair_measures(ref, mask, box)
            results[v]["rgb_mae"] = round(float(np.mean(abs(
                np.asarray(art, dtype=np.float32)[band] - frames[index][band]))), 3)
            results[v]["gap_width_mae_px"] = round(float(np.mean(abs(
                reference_widths - gap_widths(frames[index], centers)))), 3)
            tiles.append((f"{index/FPS:.3f}秒　{side}　v{v}", (
                art, pic, annotated_body(art, pic, ref, mask))))
        target_scores[source] = results
        sheet(tiles, box, 301, 1, f"{side}の袖・手とスカート脇",
              args.output / f"{source}-overlay.jpg", "原画 / モデル / 重ね合わせ")
    changes = []
    max_sole = max_hem = max_frame_pixel_lower = 0
    for i, (a, b) in enumerate(zip(*clips, strict=True)):
        max_hem = max(max_hem, abs(hem_measure(a)["broad_y"] - hem_measure(b)["broad_y"]))
        max_frame_pixel_lower = max(max_frame_pixel_lower, int(np.count_nonzero(a[528:] != b[528:])))
        mask_a, mask_b = model_mask(a), model_mask(b)
        for x0, x1 in ((220, 322), (322, 426)):
            fa, fb = foot(mask_a, x0, x1), foot(mask_b, x0, x1)
            max_sole = max(max_sole, *abs(np.asarray(fa) - fb))
        y, x = np.where(np.any(a != b, axis=2))
        if x.size:
            changes.append({"frame": i, "bounds_xyxy": [int(x.min()), int(y.min()),
                                                       int(x.max()), int(y.max())]})
    idle = [next(i for i in range(len(frames))
                 if all(np.array_equal(f, frames[0]) for f in frames[i:])) for frames in clips]
    report = {
        "fps": FPS, "samples": len(rows), "targets": target_scores, "changes": changes,
        "max_sole_xy_delta_px": max_sole, "max_hem_y_delta_px": max_hem,
        "lower_body_max_changed_channels": max_frame_pixel_lower, "idle_return_frames": idle,
    }
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if max_sole or max_hem or max_frame_pixel_lower or idle[0] != idle[1]:
        raise ValueError("A protected lower-body measurement or the idle return changed")
    if not all(v[67]["rgb_mae"] < v[66]["rgb_mae"] and
               v[67]["gap_width_mae_px"] < v[66]["gap_width_mae_px"] for v in target_scores.values()):
        raise ValueError("One of the target areas did not get closer to the artwork")
    playback(args.output / "v66-v67-shift.mp4", clips)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scratch", "classes", "cubism", "output"):
        parser.add_argument(name, type=Path)
    main(parser.parse_args())
