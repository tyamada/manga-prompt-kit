"""Check the bow's single eyelid stroke at closing and reopening."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v60/source"))
from verify_bow_ears import BG, FPS, FULL, TRACKING, box_crop, draw_label, metrics, motion_rows, previous, sheet

FACE = (269, 160, 374, 260)
KEYS = (70, 100)
PRESERVE = (0, 26, 48, 56, 74, 94, 116, 140, 160)


def layer_counts(runtime, rows, args, layer_filter):
    inputs = args.scratch / "lid-probe.csv"
    with inputs.open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(row.values() for row in rows)
    refs = json.loads(next(runtime.glob("*.model3.json")).read_text(encoding="utf-8"))["FileReferences"]
    command = [
        str(args.cubism / "jre/bin/java.exe"), "-Djava.library.path=" + str(args.cubism / "dll64"),
        f"-Dlayer={layer_filter}", "-cp", f"{args.classes};{args.cubism / 'lib/Live2DCubismCore.jar'}",
        "RenderComparison", str(runtime / refs["Moc"]),
        ",".join(str(runtime / file) for file in refs["Textures"]), str(inputs), ",".join(rows[0]),
    ]
    data = subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout
    images = np.frombuffer(data, dtype=np.uint8).reshape(len(rows), 960, 640, 3)
    return np.count_nonzero(np.any(images != BG, axis=-1), axis=(1, 2)).tolist()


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
                draw_label(draw, (x + 3, 40), ("v61 修正前", "v62 修正後")[j], 19)
                page.paste(box_crop(pic, FULL, 616), (x + 5, 67))
                draw_label(draw, (x + 304, 117), "まぶた")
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
    versions = (61, 62)
    runtimes = [DEV / f"{TRACKING}{v}" / "runtime" for v in versions]
    rows = motion_rows(runtimes[0], "bow")
    for motion in (runtimes[0] / "motions").glob("*.json"):
        if motion.read_bytes() != (runtimes[1] / "motions" / motion.name).read_bytes():
            raise ValueError(f"Motion changed: {motion.name}")
    frames = [previous.preview_runtime.render(runtime, rows, args.scratch, args.classes, args.cubism,
                                              f"phase25-bow-v{v}-lids")
              for runtime, v in zip(runtimes, versions, strict=True)]
    old, new = [metrics(clip) for clip in frames]
    max_hem = int(np.max(np.abs(np.asarray(old["hem_y"]) - new["hem_y"])))
    max_sole = float(np.max(np.abs(np.asarray(old["sole_xy"]) - new["sole_xy"])))
    protected = all(np.array_equal(a[:, :286], b[:, :286]) and np.array_equal(a[:, 357:], b[:, 357:])
                    and np.array_equal(a[254:], b[254:])
                    for a, b in zip(*frames, strict=True))
    stripe = old["stripe_bright_x_counts"] == new["stripe_bright_x_counts"]
    fixed = {i: bool(np.array_equal(frames[0][i], frames[1][i])) for i in PRESERVE}
    changed = [i for i, (a, b) in enumerate(zip(*frames, strict=True)) if not np.array_equal(a, b)]
    probes = [rows[i] for i in KEYS]
    layers = {
        v: {"open_lid_pixels": layer_counts(runtime, probes, args, "(UpperLid|LowerLid)[LR]"),
            "closed_lid_pixels": layer_counts(runtime, probes, args, "Blink[LR]")}
        for v, runtime in zip(versions, runtimes, strict=True)
    }
    report = {"fps": FPS, "samples": len(rows), "comparison_frames": KEYS, "drawn_lid_pixels": layers,
              "ears_and_shoulders_pixels_match": protected, "stripe_counts_match_All_frames": stripe,
              "unchanged_pixel_samples": fixed, "max_hem_y_delta_px": max_hem,
              "max_sole_xy_delta_px": max_sole, "idle_return_frame_v62": new["idle_return_frame"],
              "changed_frame_range": [changed[0], changed[-1]]}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    if max_hem or max_sole or not protected or not stripe or not all(fixed.values()):
        raise RuntimeError("A protected area or pose of the model changed")
    if any(layers[62]["open_lid_pixels"]) or not all(layers[62]["closed_lid_pixels"]):
        raise RuntimeError("The transition must show only the closed eyelid stroke")

    pictures = [[Image.fromarray(frame) for frame in clip] for clip in frames]
    panels = [(f"{i/FPS:.3f}秒　{label}", (pictures[0][i], pictures[1][i],
                                         Image.blend(pictures[0][i], pictures[1][i], .5)))
              for i, label in ((68, "閉じる途中"), (70, "閉じ際"), (74, "閉眼"),
                               (100, "開き始め"), (102, "開く途中"))]
    sheet(panels, FACE, 177, 1, "「お礼」まぶたの線", args.output / "lid-comparison.jpg",
          "v61 修正前 / v62 修正後 / 重ね合わせ")
    playback(args.output / "v61-v62-bow.mp4", pictures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
