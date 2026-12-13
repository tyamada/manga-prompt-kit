"""Audit the six v77 expressions and their face controls from a fixed camera."""
import argparse
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

from compare_baseline import BG, DEV, TRACKING, box_crop, face_art, face_inputs, keys, previous, sheet
from compare_bow_art import draw_label

FPS = 30
DURATION = 3.0
FACE = (245, 52, 401, 211)
EYE_AREAS = {"right_eye_screen_left": (281, 127, 319, 156),
             "left_eye_screen_right": (325, 127, 369, 156)}
FEATURES = {
    "brows_and_eyes": (270, 111, 375, 160),
    "nose_and_mouth": (294, 152, 347, 188),
    "whole_face": (266, 103, 382, 194),
}
STYLES = ("通常顔", "少し考える", "静かに驚く", "安心して笑う", "微笑む", "少し困る")
LINKED = {"thinking": STYLES[1], "surprise": STYLES[2], "relieved": STYLES[3]}
REFERENCE = ("neutral", "thinking-100", "surprise-100", "relieved-100", None, None)
CONTROLS = (
    (0.00, 0, 1, 1, 0, 0, 0, 0, "開始"),
    (0.40, .5, 1, 1, 0, 0, 0, 0, "表情50%"),
    (0.80, 1, 1, 1, 0, 0, 0, 0, "表情100%"),
    (1.03, 1, .5, .5, 0, 0, .18, 0, "半目・小さく開口"),
    (1.23, 1, 0, 0, 0, 0, .42, .15, "両目閉眼・発話"),
    (1.48, 1, 0, 1, -.75, 0, .18, -.12, "左目閉眼・横視線"),
    (1.73, 1, 1, 0, .75, 0, .70, .18, "右目閉眼・横視線"),
    (1.93, 1, 1, 1, 0, -.75, 1, .18, "縦視線・最大開口"),
    (2.16, 1, 1, 1, 0, .75, .42, -.15, "逆方向の縦視線・発話"),
    (2.40, 1, 1, 1, 0, 0, 0, 0, "閉口"),
    (2.75, 0, 1, 1, 0, 0, 0, 0, "通常顔へ復帰"),
    (DURATION, 0, 1, 1, 0, 0, 0, 0, "終了"),
)
PARAMS = ("ParamEyeLOpen", "ParamEyeROpen", "ParamEyeBallX", "ParamEyeBallY",
          "ParamMouthOpenY", "ParamMouthForm")


def expression_inputs(presets):
    result = []
    for name, label, overrides in face_inputs():
        style = LINKED.get(name.split("-")[0])
        if style:
            strength = .5 if name.endswith("-50") else 1
            overrides = {k: v * strength for k, v in presets[style].items()}
            if name == "relieved-speaking":
                overrides.update(ParamMouthOpenY=.48, ParamMouthForm=.18)
        result.append((name, label, overrides))
    for style in STYLES[4:]:
        for strength in (.5, 1):
            result.append((None, f"{style} {strength:.0%}", {k: v * strength for k, v in presets[style].items()}))
    return result


def timeline(preset):
    key_times = [round(c[0] * FPS) for c in CONTROLS]
    rows = []
    for index in range(round(DURATION * FPS) + 1):
        segment = min(next((j for j, t in enumerate(key_times) if t > index), len(key_times) - 1) - 1,
                      len(key_times) - 2)
        u = (index - key_times[segment]) / (key_times[segment + 1] - key_times[segment])
        blend = u * u * (3 - 2 * u)
        a, b = CONTROLS[segment:segment + 2]
        strength, *values = [x * (1 - blend) + y * blend for x, y in zip(a[1:-1], b[1:-1], strict=True)]
        expression = {k: v * strength for k, v in preset.items()}
        strength_of_input = float(np.clip((index - key_times[2]) / (key_times[3] - key_times[2]), 0, 1))
        row = previous.row(**expression)
        expression.update({key: row[key] * (1 - strength_of_input) + value * strength_of_input
                           for key, value in zip(PARAMS, values, strict=True)})
        rows.append(previous.row(**expression))
    return rows


def rgb_difference(a, b, box):
    x0, y0, x1, y1 = box
    return round(float(np.mean(abs(a[y0:y1, x0:x1].astype(np.int16) - b[y0:y1, x0:x1]))), 3)


def face_comparison(a, b):
    x0, y0, x1, y1 = FACE
    delta = abs(a[y0:y1, x0:x1].astype(np.int16) - b[y0:y1, x0:x1])
    return {
        "face_rgb_mae_v19_v77": round(float(delta.mean()), 6),
        "face_crop_identical_to_v19": not bool(delta.any()),
        "face_crop_max_rgb_level_delta": int(delta.max()),
        "face_crop_changed_pixels": int(np.any(delta, axis=2).sum()),
    }


def movie(path, timeline_frames, arts):
    width, height = 1160, 736
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{width}x{height}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for style, frames, art, reference_name in zip(STYLES, timeline_frames, arts, REFERENCE, strict=True):
            ref_crop = box_crop(art, FACE, 471)
            for i, frame in enumerate(frames):
                t = i / FPS
                board = Image.new("RGB", (width, height), BG)
                pen = ImageDraw.Draw(board)
                draw_label(pen, (22, 17), f"瀬尾凪 v77　{style}　{t:.2f} 秒", 31)
                draw_label(pen, (32, 76), "表情原画v2" if reference_name else "参照　通常顔の原画", 22)
                draw_label(pen, (606, 76), "Cubism Core　固定画角", 22)
                board.paste(ref_crop, (45, 123))
                board.paste(box_crop(Image.fromarray(frame), FACE, 471), (620, 123))
                name = next((c[-1] for c in reversed(CONTROLS) if i >= round(c[0] * FPS)), "開始")
                draw_label(pen, (31, 641), f"確認入力　{name}", 22)
                draw_label(pen, (31, 694), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 15)
                video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg export failed")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    runtime = DEV / f"{TRACKING}77/runtime"
    baseline = DEV / f"{TRACKING}19/runtime"
    presets = keys(runtime)
    inputs = expression_inputs(presets)
    static_rows = [previous.row(**values) for _, _, values in inputs]
    old = previous.preview_runtime.render(baseline, static_rows, args.scratch, args.classes,
                                          args.cubism, "expressions-v19-reference")
    groups = [timeline(presets[name]) for name in STYLES]
    gaze_checks = []
    for style, group in zip(STYLES, groups, strict=True):
        for probe, closed in ((4, tuple(EYE_AREAS)), (5, ("left_eye_screen_right",)),
                              (6, ("right_eye_screen_left",))):
            index = round(CONTROLS[probe][0] * FPS)
            saved = group[index]
            opposite = saved | {"ParamEyeBallX": -saved["ParamEyeBallX"] or .9, "ParamEyeBallY": -.8}
            gaze_checks.append((style, index, closed, saved, opposite))
    rows = (static_rows + [row for group in groups for row in group]
            + [row for *_, before, after in gaze_checks for row in (before, after)])
    rendered = previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                                args.cubism, "expressions-v77")
    static = rendered[:len(inputs)]
    offset = len(inputs)
    dynamic = []
    for group in groups:
        dynamic.append(rendered[offset:offset + len(group)])
        offset += len(group)
    report = {"baseline": "v19", "version": "v77", "fps": FPS, "canvas": [640, 960],
              "face_regions": FEATURES, "static": [], "transitions": [],
              "closed_eye_gaze_checks": []}
    presets_tiles, controls_tiles, combined_tiles = [], [], []
    for (name, label, values), before, after in zip(inputs, old, static, strict=True):
        art = face_art(name or "neutral")
        model = Image.fromarray(after)
        title = label + ("（通常顔参照）" if name is None else "")
        tiles = presets_tiles if name is None or name == "neutral" or name.startswith(
            ("thinking", "surprise", "relieved")) else controls_tiles
        tiles.append((title, (art, model, Image.blend(art, model, .5))))
        report["static"].append({"name": name, "label": label, "values": values,
            "registered_rgb_mae": ({key: rgb_difference(np.asarray(art), after, box)
                                    for key, box in FEATURES.items()} if name else None),
            **face_comparison(before, after)})
    for style, frames, group in zip(STYLES, dynamic, groups, strict=True):
        for probe in (3, 4, 5, 6, 7, 8):
            c = CONTROLS[probe]
            midpoint = round(c[0] * FPS)
            combined_tiles.append((f"{style}　{c[-1]}",
                                   tuple(Image.fromarray(frames[i]) for i in
                                         (midpoint - 2, midpoint, midpoint + 2))))
        report["transitions"].append({"expression": style, "frames": len(frames),
            "start_end_face_rgb_mae": rgb_difference(frames[0], frames[-1], FACE),
            "control_samples": [{"frame": round(c[0] * FPS), "label": c[-1],
                                 "values": group[round(c[0] * FPS)]} for c in CONTROLS]})
    sheet(presets_tiles, FACE, 152, 2, "v77　通常顔と表情",
          args.output / "presets.jpg", "原画 / v77 / 重ね合わせ")
    sheet(controls_tiles, FACE, 152, 2, "v77　半目・閉眼・視線・口の開閉",
          args.output / "controls.jpg", "原画 / v77 / 重ね合わせ")
    sheet(combined_tiles, (267, 102, 378, 193), 118, 3, "v77　表情と入力の組み合わせ",
          args.output / "combined.jpg", "直前2コマ / 指定コマ / 直後2コマ")
    for i, (style, index, closed, _, _) in enumerate(gaze_checks):
        a, b = rendered[offset + 2*i:offset + 2*i + 2]
        values = {eye: rgb_difference(a, b, area) for eye, area in EYE_AREAS.items()}
        report["closed_eye_gaze_checks"].append(
            {"expression": style, "frame": index, "closed": closed, "eye_rgb_mae": values})
    (args.output / "measurements.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)
                                                   + "\n", encoding="utf-8")
    movie(args.output / "expressions-v77.mp4", dynamic,
          [face_art(name or "neutral") for name in REFERENCE])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scratch", "classes", "cubism", "output"):
        parser.add_argument(name, type=Path)
    main(parser.parse_args())
