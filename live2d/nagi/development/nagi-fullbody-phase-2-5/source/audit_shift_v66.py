"""Compare v66's complete weight shift with the approved v3 artwork."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

from compare_baseline import (
    BG, DEV, TRACKING, annotated_body, body_image, box_crop, exterior, foot,
    model_mask, pair_measures, previous, read, sheet,
)
from compare_bow_art import draw_label, silhouette_peak

FPS = 60
POSES = ((0, 0), (30, 1), (56, 2), (106, 3), (136, 4), (184, 0))
LABELS = ("待機", "重心移動01", "重心移動02", "重心移動03", "重心移動04")
FULL = (95, 21, 545, 936)
HANDS = (178, 385, 462, 570)
HEM = (259, 498, 390, 565)
REGIONS = {"screen_left_cuff_hand": (178, 413, 254, 567),
           "screen_right_cuff_hand": (389, 413, 462, 567),
           "shoes": (220, 878, 426, 932)}


def references(index):
    position = bisect_right([i for i, _ in POSES], index) - 1
    before = POSES[position][1]
    if index == POSES[position][0] or position == len(POSES) - 1:
        return before, before
    return before, POSES[position + 1][1]


def hem_measure(frame):
    region = frame[528:560, 272:369].astype(np.int16)
    skin = (region[..., 0] > 140) & (region[..., 0] - region[..., 2] > 24)
    broad = 528 + np.flatnonzero(skin.sum(axis=1) >= 40)[0]
    region = frame[528:550, 308:331].astype(np.int16)
    skin = (region[..., 0] > 150) & (region[..., 0] - region[..., 2] > 25)
    ys, xs = np.where(skin)
    return {"broad_y": int(broad), "inner_skin_top_xy": [int(xs[0] + 308), int(ys[0] + 528)]}


def playback(out, pictures, arts):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1560x864", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, picture in enumerate(pictures):
            a, b = references(i)
            canvas = Image.new("RGB", (1560, 864), BG)
            pen = ImageDraw.Draw(canvas)
            draw_label(pen, (18, 8), f"瀬尾凪「左右の重心移動」  {i/FPS:.3f}秒", 27)
            for j, (label, scene) in enumerate(zip((LABELS[a], "v66 Cubism Core", LABELS[b]),
                                                   (arts[a], picture, arts[b]), strict=True)):
                x = 520 * j
                draw_label(pen, (x + 15, 49), label, 19)
                canvas.paste(box_crop(scene, FULL, 678), (x + 11, 96))
                canvas.paste(box_crop(scene, HANDS, 100), (x + 345, 391))
                canvas.paste(box_crop(scene, (250, 845, 387, 928), 92), (x + 345, 663))
            draw_label(pen, (18, 823), "左と右に参照原画　各列の小窓は袖口・手・裾と靴底　瀬尾凪 / こまいろ日和 / CC BY 4.0", 17)
            video.stdin.write(canvas.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg export failed")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    runtime = DEV / f"{TRACKING}66/runtime"
    motion_path = runtime / "motions/shift.motion3.json"
    motion = read(motion_path)
    duration = motion["Meta"]["Duration"]
    sample = previous.preview_runtime.sample
    rows = [previous.row(**{c["Id"]: sample(c, min(i / FPS, duration))
                           for c in motion["Curves"]})
            for i in range(round(FPS * duration) + 1)]
    frames = previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                             args.cubism, "shift-v66-audit")
    pictures = [Image.fromarray(frame) for frame in frames]
    masks = [exterior(model_mask(frame)) for frame in frames]
    original = [body_image(name) for name in ("idle", *(f"shift-{i:02d}" for i in range(1, 5)))]
    arts = [image for image, _ in original]
    art_masks = [exterior(mask) for _, mask in original]
    key_metrics, key_tiles, hand_tiles = [], [], []
    for index, ref in POSES:
        mask, art_mask = masks[index], art_masks[ref]
        overlay = annotated_body(arts[ref], pictures[index], art_mask, mask)
        title = f"{index/FPS:.3f}秒　{LABELS[ref]}"
        key_tiles.append((title, (arts[ref], pictures[index], overlay)))
        hand_tiles.append((title, (arts[ref], pictures[index], overlay)))
        key_metrics.append({
            "frame": index, "original": LABELS[ref],
            "outline": pair_measures(art_mask, mask),
            "peak": silhouette_peak(art_mask, mask),
            "regions": {label: pair_measures(art_mask, mask, box) for label, box in REGIONS.items()},
        })
    detail = []
    for i, label in ((39, "袖口と指先"), (90, "中央に向かうときの指先とひだ"),
                     (118, "右へ移る途中の裾"), (122, "右へ移る途中の裾"),
                     (126, "右へ移る途中の裾"), (171, "待機へ戻る途中の袖口と指先")):
        a, b = references(i)
        detail.append((f"{i/FPS:.3f}秒　{label}（{LABELS[a]} → {LABELS[b]}）",
                       (arts[a], pictures[i], arts[b])))
    foot_bounds = (237, 843, 401, 930)
    foot_tiles = []
    for i in (0, 30, 56, 90, 106, 122, 136, 171, 184):
        a, b = references(i)
        foot_tiles.append((f"{i/FPS:.3f}秒", (arts[a], pictures[i], arts[b])))
    sheet(key_tiles, FULL, 410, 2, "固定画角　待機・重心移動01〜04",
          args.output / "key-poses.jpg", "原画 / v66 / 重ね合わせ　青緑＝原画側　朱＝v66側")
    sheet(hand_tiles, HANDS, 166, 1, "袖口・指先・スカートのひだ",
          args.output / "hands-and-pleats.jpg", "原画 / v66 / 重ね合わせ")
    sheet(detail, HANDS, 166, 1, "途中姿勢　袖口・指先・ひだ",
          args.output / "transitions.jpg", "前の原画 / v66 / 次の原画")
    sheet(detail[2:5], HEM, 128, 1, "途中姿勢　裾中央の縁",
          args.output / "hem-detail.jpg", "重心移動03 / v66 / 重心移動04")
    sheet(foot_tiles, foot_bounds, 96, 1, "靴底の接地",
          args.output / "feet.jpg", "前の原画 / v66 / 次の原画")
    measures = [{"frame": i, "seconds": round(i / FPS, 3),
                 "sole_xy": [foot(mask, 220, 322), foot(mask, 322, 426)],
                 **hem_measure(frame)} for i, (mask, frame) in enumerate(zip(masks, frames, strict=True))]
    feet = np.asarray([m["sole_xy"] for m in measures])
    report = {
        "model": "v66", "motion": motion_path.name, "canvas": [640, 960], "fps": FPS,
        "duration": duration, "samples": len(frames), "pose_comparisons": key_metrics,
        "art_hem": {label: hem_measure(np.asarray(art)) for label, art in zip(LABELS, arts, strict=True)},
        "art_sole_xy": {label: [foot(mask, 220, 322), foot(mask, 322, 426)]
                        for label, mask in zip(LABELS, art_masks, strict=True)},
        "sole_min_xy": feet.min(axis=0).tolist(), "sole_max_xy": feet.max(axis=0).tolist(),
        "idle_return_frame": next(i for i in range(len(frames))
                                  if all(np.array_equal(f, frames[0]) for f in frames[i:])),
        "frame_measures": measures,
    }
    (args.output / "measurements.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")
    playback(args.output / "playback.mp4", pictures, arts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scratch", "classes", "cubism", "output"):
        parser.add_argument(name, type=Path)
    main(parser.parse_args())
