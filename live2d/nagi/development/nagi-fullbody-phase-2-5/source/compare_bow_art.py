"""Compare the integrated bow with the approved artwork in one fixed camera."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from compare_baseline import (
    BG, DEV, TRACKING, annotated_body, body_image, box_crop, exterior,
    foot, mask_edge, model_mask, pair_measures, previous, read, sheet,
)

FPS = 60
KEYS = (0, 26, 48, 74, 116, 160)
ART = ("idle", "bow-01", "bow-02", "bow-03", "bow-04", "idle")
LABELS = ("待機", "お礼01", "お礼02", "お礼03", "お礼04", "待機")
FULL = (98, 25, 542, 936)
UPPER = (162, 78, 475, 461)
INK = "#182b3d"


def draw_label(draw, xy, text, size=15):
    draw.text(xy, text, font=font(size), fill=INK)


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", size)


def silhouette_peak(ref, model):
    a, b = mask_edge(ref), mask_edge(model)
    peaks = {}
    for label, origin, target in (("reference", a, b), ("model", b, a)):
        distance = cv2.distanceTransform((~target).astype("uint8"), cv2.DIST_L2,
                                         cv2.DIST_MASK_PRECISE) * origin
        y, x = np.unravel_index(distance.argmax(), distance.shape)
        peaks[label] = {"xy": [int(x), int(y)], "distance_px": round(float(distance[y, x]), 2)}
    return peaks


def stripe(frame, y):
    lines = np.asarray(frame)[y - 1:y + 2, 205:435].astype("float32").mean(axis=2)
    return int(np.count_nonzero(lines[1] - (lines[0] + lines[2]) / 2 > 6))


def playback(output, pictures, arts, keys, version):
    fulls = [box_crop(art, FULL, 598) for art in arts]
    uppers = [box_crop(art, UPPER, 192) for art in arts]
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1320x684", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output / "playback.mp4")]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, pic in enumerate(pictures):
            before = min(len(keys) - 2, bisect_right(keys, i) - 1)
            board = Image.new("RGB", (1320, 684), BG)
            pen = ImageDraw.Draw(board)
            draw_label(pen, (14, 6), f"瀬尾凪「お礼」  {i/FPS:.3f}秒", 24)
            draw_label(pen, (18, 43), f"前の原画　{LABELS[before]}")
            draw_label(pen, (321, 43), f"v{version}　Cubism Core")
            draw_label(pen, (625, 43), f"次の原画　{LABELS[before + 1]}")
            draw_label(pen, (925, 43), f"上半身　前の原画 / v{version} / 次の原画")
            for x, image in ((18, fulls[before]), (321, box_crop(pic, FULL, 598)),
                             (625, fulls[before + 1])):
                board.paste(image, (x, 63))
            board.paste(uppers[before], (990, 66))
            board.paste(box_crop(pic, UPPER, 192), (990, 265))
            board.paste(uppers[before + 1], (990, 464))
            draw_label(pen, (14, 660), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 13)
            video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg failed")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    runtime = DEV / f"{TRACKING}{args.version}" / "runtime"
    motion = read(runtime / "motions/bow.motion3.json")
    duration = motion["Meta"]["Duration"]
    sample = previous.preview_runtime.sample
    rows = [previous.row(**{c["Id"]: sample(c, min(i / FPS, duration))
                            for c in motion["Curves"]})
            for i in range(round(FPS * duration) + 1)]
    frames = previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                             args.cubism, f"phase25-bow-v{args.version}")
    pictures = [Image.fromarray(frame) for frame in frames]
    masks = [exterior(model_mask(frame)) for frame in frames]
    refs = [body_image(name) for name in ART]
    overlays, measurements = [], []
    for i, (art, alpha), label in zip(KEYS, refs, LABELS, strict=True):
        ref = exterior(alpha)
        overlays.append((f"{i/FPS:.3f}秒　{label}", (
            art, pictures[i], annotated_body(art, pictures[i], ref, masks[i]),
        )))
        measurements.append({
            "reference": label, "frame": i, "seconds": round(i / FPS, 3),
            "full_outline": pair_measures(ref, masks[i]),
            "upper_outline": pair_measures(ref, masks[i], (160, 25, 495, 307)),
            "outer_edge_maxima": silhouette_peak(ref, masks[i]),
        })
    sheet(overlays, FULL, 385, 2, f"「お礼」 v{args.version}　待機・4姿勢の全身比較",
          args.output / "key-poses.jpg", f"原画 / v{args.version} / 重ね合わせ　青緑＝原画側　朱＝v52側")

    probes = (
        (10, 0, "0.167秒　横線の出始め"),
        (26, 1, "0.433秒　頭頂・肩・袖の外縁"),
        (36, 1, "0.600秒　襟・袖・後ろ髪"),
        (48, 2, "0.800秒　肩・上腕袖の外縁"),
        (62, 2, "1.033秒　肩・襟まわり"),
        (74, 3, "1.233秒　目の開き・後ろ髪"),
        (104, 3, "1.733秒　戻りの肩・襟・前髪"),
        (116, 4, "1.933秒　肩と袖脇の後ろ髪"),
        (128, 4, "2.133秒　袖の陰影・後ろ髪"),
        (136, 4, "2.267秒　待機に戻る直前の横線"),
        (140, 5, "2.333秒　待機復帰"),
    )
    details = [(f"{caption}（参照 {LABELS[ref]}）",
                (refs[ref][0], pictures[i], Image.blend(refs[ref][0], pictures[i], .5)))
               for i, ref, caption in probes]
    sheet(details, UPPER, 287, 2, f"「お礼」 v{args.version}　時刻と部位",
          args.output / "details.jpg", f"参照原画 / v{args.version} / 半透明の重ね合わせ")
    hem = (205, 482, 437, 690)
    sheet([(f"{i/FPS:.3f}秒　{LABELS[j]}", (refs[j][0], pictures[i],
              Image.blend(refs[j][0], pictures[i], .5))) for j, i in enumerate(KEYS)],
          hem, 145, 2, f"「お礼」 v{args.version}　裾・太ももの比較", args.output / "hem.jpg",
          f"原画 / v{args.version} / 半透明の重ね合わせ")
    playback(args.output, pictures, [ref[0] for ref in refs], KEYS, args.version)

    feet = np.asarray([[foot(mask, 220, 322), foot(mask, 322, 426)] for mask in masks])
    stripe_rows = {y: [stripe(frame, y) for frame in frames] for y in (334, 605)}
    report = {
        "version": args.version, "canvas": [640, 960], "sampling_fps": FPS,
        "duration": duration, "samples": len(frames), "poses": measurements,
        "foot_xy_drift_px": np.max(abs(feet - feet[0]), axis=0).tolist(),
        "returns_to_identical_idle_from_frame":
            next(i for i in range(len(frames)) if all(np.array_equal(f, frames[0]) for f in frames[i:])),
        "stripe_scan": {y: {"model": counts, "art": [stripe(art, y) for art, _ in refs]}
                        for y, counts in stripe_rows.items()},
    }
    (args.output / "measurements.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--version", type=int, default=52)
    main(parser.parse_args())
