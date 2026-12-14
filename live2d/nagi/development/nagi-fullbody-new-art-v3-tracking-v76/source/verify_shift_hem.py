"""Check the local hem color change and preserve the rest of the motion."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

from prepare_shift_hem import DEV, OUT_X, OUT_Y, hem_band

sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from audit_shift_v66 import FPS, FULL, draw_label, hem_measure
from compare_baseline import BG, TRACKING, body_image, box_crop, foot, model_mask, previous, read, sheet

DETAIL = (190, 468, 292, 569)
REGION = (226, 515, 272, 548)


def full_hem_band(reference):
    # Track the original fabric-to-leg/background boundary at every column
    # with skirt fabric, including the center and the screen-right edge.
    area = reference[514:556, 226:414]
    red, green, blue = np.moveaxis(area, -1, 0)
    cloth = (red < 135) & (blue > red + 4) & (green < 140)
    rows = np.arange(514, 556)[:, None]
    edge = np.max(np.where(cloth, rows, -1), axis=0)
    band = np.zeros(reference.shape[:2], dtype=bool)
    band[510:560, 226:414] = abs(np.arange(510, 560)[:, None] - edge) <= 4
    return band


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
                draw_label(pen, (x, 56), ("v75 修正前", "v76 修正後")[column], 21)
                page.paste(box_crop(pic, FULL, 698), (x, 87))
                draw_label(pen, (x + 365, 253), "画面左の裾・手")
                page.paste(box_crop(pic, DETAIL, 308), (x + 365, 282))
                page.paste(box_crop(pic, (243, 843, 399, 931), 105), (x + 365, 643))
            draw_label(pen, (14, 807), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 15)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg export failed")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    runtimes = [DEV / f"{TRACKING}{v}/runtime" for v in (75, 76)]
    old, new = runtimes
    if any((new / "motions" / p.name).read_bytes() != p.read_bytes()
           for p in (old / "motions").glob("*.json")):
        raise ValueError("An inherited motion changed")
    motion = read(old / "motions/shift.motion3.json")
    duration = motion["Meta"]["Duration"]
    sample = previous.preview_runtime.sample
    rows = [previous.row(**{c["Id"]: sample(c, min(i / FPS, duration))
                            for c in motion["Curves"]})
            for i in range(round(FPS * duration) + 1)]
    clips = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                             args.cubism, f"shift-hem-{v}")
             for v, runtime in zip((75, 76), runtimes, strict=True)]
    art, _ = body_image("shift-01")
    reference = np.asarray(art, dtype=np.float32)
    weight = hem_band(OUT_X, OUT_Y)
    # Measure the visible fringe separately from opaque fabric and skin.
    pale_edge = (np.max(abs(reference - BG), axis=2) < 36) & (OUT_X < 245)
    errors = {v: np.mean(abs(clip[30] - reference), axis=2)
              for v, clip in zip((75, 76), clips, strict=True)}
    error = {v: float(np.average(e, weights=weight)) for v, e in errors.items()}
    fringe_error = {v: float(np.average(e, weights=weight * pale_edge)) for v, e in errors.items()}
    full_band = full_hem_band(reference)
    full_error = {v: float(np.mean(e[full_band])) for v, e in errors.items()}
    x0, y0, x1, y1 = REGION
    changes, max_sole, max_hem, max_local_hem = [], 0, 0, 0
    for i, (a, b) in enumerate(zip(*clips, strict=True)):
        ha, hb = hem_measure(a), hem_measure(b)
        max_hem = max(max_hem, abs(ha["broad_y"] - hb["broad_y"]))
        max_local_hem = max(max_local_hem, abs(ha["inner_skin_top_xy"][1] - hb["inner_skin_top_xy"][1]))
        mask_a, mask_b = model_mask(a), model_mask(b)
        for start, end in ((220, 322), (322, 426)):
            max_sole = max(max_sole, *abs(np.asarray(foot(mask_a, start, end)) - foot(mask_b, start, end)))
        changed = np.any(a != b, axis=2)
        ys, xs = np.where(changed)
        if xs.size:
            bounds = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
            changes.append({"frame": i, "bounds_xyxy": bounds, "pixels": int(xs.size)})
            if bounds[0] < x0 or bounds[1] < y0 or bounds[2] >= x1 or bounds[3] >= y1:
                raise ValueError(f"A protected pixel changed at frame {i}: {bounds}")
    idle = [next(i for i in range(len(clip))
                 if all(np.array_equal(f, clip[0]) for f in clip[i:])) for clip in clips]
    poses = [np.array_equal(clips[0][i], clips[1][i]) for i in (56, 106, 136)]
    report = {
        "fps": FPS, "samples": len(rows), "hem_band_rgb_mae_0_to_255": {v: round(e, 6) for v, e in error.items()},
        "background_facing_fringe_rgb_mae_0_to_255": {v: round(e, 6) for v, e in fringe_error.items()},
        "full_hem_rgb_mae_0_to_255": {v: round(e, 6) for v, e in full_error.items()},
        "comparison_region_xyxy": REGION, "changes": changes,
        "max_sole_xy_delta_px": max_sole, "max_hem_y_delta_px": max_hem,
        "max_central_hem_y_delta_px": max_local_hem, "idle_return_frames": idle,
        "poses_shift_02_to_04_unchanged": [bool(pose) for pose in poses],
    }
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if (not changes or error[76] >= error[75] or fringe_error[76] >= fringe_error[75]
            or full_error[76] >= full_error[75]):
        raise ValueError("The background-facing fringe did not get closer to the artwork")
    if max_sole or max_hem or max_local_hem or idle[0] != idle[1] or not all(poses):
        raise ValueError("A protected pose or measurement changed")
    before, after = [Image.fromarray(clip[30]) for clip in clips]
    sheet([("0.500秒　裾の縁の色と手の輪郭", (art, before, after))],
          DETAIL, 360, 1, "重心移動01と裾の比較", args.output / "shift-01-hem.jpg",
          "原画 / v75 / v76")
    sheet([("0.500秒　裾の全幅", (art, before, after))],
          (195, 450, 451, 574), 220, 1, "重心移動01とスカートの裾全体",
          args.output / "shift-01-full-hem.jpg", "原画 / v75 / v76")
    playback(args.output / "v75-v76-shift.mp4", clips)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scratch", "classes", "cubism", "output"):
        parser.add_argument(name, type=Path)
    main(parser.parse_args())
