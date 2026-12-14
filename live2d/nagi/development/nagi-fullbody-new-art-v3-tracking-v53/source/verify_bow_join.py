"""Measure both repaired bow seams and produce fixed-camera comparisons."""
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
from compare_bow_art import (
    BG, FPS, TRACKING, box_crop, draw_label, exterior, foot, model_mask,
    previous, read, sheet, stripe,
)

FULL = (120, 27, 520, 939)
TORSO = (193, 292, 447, 375)
THIGHS = (237, 577, 404, 635)
STRIPES = (334, 605)


def motion_rows(runtime, name, times=None):
    motion = read(runtime / "motions" / f"{name}.motion3.json")
    duration = motion["Meta"]["Duration"]
    if times is None:
        times = [min(i / FPS, duration) for i in range(round(duration * FPS) + 1)]
    sample = previous.preview_runtime.sample
    return [previous.row(**{curve["Id"]: sample(curve, time) for curve in motion["Curves"]})
            for time in times]


def hem(frame):
    # At the center of the skirt, find the first row of exposed thigh skin.
    region = frame[475:600, 263:379].astype("int16")
    skin = (region[:, :, 0] > 145) & (region[:, :, 0] - region[:, :, 2] > 24)
    return int(np.flatnonzero(skin.sum(axis=1) >= 36)[0] + 475)


def region_error(before, after):
    delta = np.max(np.abs(before.astype("int16") - after.astype("int16")), axis=2)
    return {"pixels_changed": int(np.count_nonzero(delta)),
            "pixels_changed_over_2_levels": int(np.count_nonzero(delta > 2))}


def metrics(frames):
    masks = [exterior(model_mask(frame)) for frame in frames]
    return {"hem_y": [hem(frame) for frame in frames],
            "sole_xy": [[foot(mask, 220, 322), foot(mask, 322, 426)] for mask in masks],
            "stripe_bright_x_counts": {y: [stripe(frame, y) for frame in frames] for y in STRIPES},
            "idle_return_frame": next(i for i in range(len(frames))
                                      if all(np.array_equal(f, frames[0]) for f in frames[i:]))}


def playback(path, stacked):
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", "1360x720", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
               "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as video:
        for i, pair in enumerate(zip(*stacked, strict=True)):
            board = Image.new("RGB", (1360, 720), BG)
            pen = ImageDraw.Draw(board)
            draw_label(pen, (16, 5), f"瀬尾凪「お礼」　{i/FPS:.3f}秒", 23)
            for index, pic in enumerate(pair):
                x = 16 + 680 * index
                draw_label(pen, (x, 38), ("v52 修正前" if index == 0 else "v53 修正後"), 19)
                board.paste(box_crop(pic, FULL, 621), (x, 69))
                draw_label(pen, (x + 301, 160), "袖・胴・後ろ髪")
                board.paste(box_crop(pic, TORSO, 109), (x + 300, 188))
                draw_label(pen, (x + 301, 375), "太もも")
                board.paste(box_crop(pic, THIGHS, 109), (x + 300, 401))
            draw_label(pen, (20, 692), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg failed")


def main(args):
    cv2.setNumThreads(2)
    args.output.mkdir(parents=True, exist_ok=True)
    args.scratch.mkdir(parents=True, exist_ok=True)
    runtimes = [DEV / f"{TRACKING}{version}" / "runtime" for version in (52, 53)]
    main_rows = motion_rows(runtimes[0], "bow")
    probes = [(name, time) for name, times in
              (("wave", (.8, 1.7)), ("explain", (.83, 1.2)), ("shift", (1.5, 2.0)))
              for time in times]
    rows = main_rows + [motion_rows(runtimes[0], name, [t])[0] for name, t in probes]
    frames52, frames53 = [
        previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                        f"phase25-bow-v{version}-join")
        for runtime, version in zip(runtimes, (52, 53), strict=True)
    ]
    count = len(main_rows)
    before, after = metrics(frames52[:count]), metrics(frames53[:count])
    report = {
        "fps": FPS, "samples": count, "source_join_y": [357, 646], "render_probe_y": STRIPES,
        "v52": before, "v53": after,
        "max_hem_delta": int(np.max(np.abs(np.asarray(before["hem_y"]) - after["hem_y"]))),
        "max_sole_delta": np.max(np.abs(np.asarray(before["sole_xy"]) - after["sole_xy"]),
                                axis=0).tolist(),
        "other_motion_probes": [
            {"motion": name, "time": at, **region_error(frames52[count+i], frames53[count+i])}
            for i, (name, at) in enumerate(probes)
        ],
    }
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("max_hem_delta", "max_sole_delta", "other_motion_probes")}))
    print({y: tuple(max(m["stripe_bright_x_counts"][y]) for m in (before, after)) for y in STRIPES})

    pics = [[Image.fromarray(frame) for frame in frames[:count]] for frames in (frames52, frames53)]
    for box, indices, title, filename in (
        (TORSO, (10, 26, 62, 74, 104, 139), "袖・胴・後ろ髪の横線", "torso-seam.jpg"),
        (THIGHS, (0, 10, 74, 116, 140, 160), "太ももの横線", "thigh-seam.jpg"),
    ):
        comparisons = [(f"{i/FPS:.3f}秒", (pics[0][i], pics[1][i],
                        Image.blend(pics[0][i], pics[1][i], .5))) for i in indices]
        sheet(comparisons, box, 92, 1, title, args.output / filename,
              "v52 修正前 / v53 修正後 / 半透明の重ね合わせ")
    playback(args.output / "v52-v53-bow.mp4", pics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
