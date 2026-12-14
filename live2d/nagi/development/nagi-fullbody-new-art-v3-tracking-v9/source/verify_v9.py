"""Package v9 and compare both models in a fixed Cubism Core camera."""
import argparse
import math
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
V8 = ROOT.with_name(ROOT.name.removesuffix("9") + "8")
sys.path.insert(0, str(V8 / "source"))
from compare_expression_originals import BG, CREDIT, EXPRESSION_ART, audit, face_art, label, tile, tracking
from compare_face_features import HEAD, hair_color, hair_edges, hair_overlay

OUT = ROOT / "preview"
EXPRESSIONS = ("通常顔", "少し考える", "静かに驚く", "安心して笑う")
ANGLES = audit.ANGLES


def package(work):
    target = ROOT / "runtime"
    old_model = next((V8 / "runtime").glob("*.model3.json"))
    model = tracking.read(old_model)
    refs = model["FileReferences"]
    refs["Moc"] = ROOT.name + ".moc3"
    refs["Textures"] = [f"texture_{i}.png" for i in range(len(refs["Textures"]))]
    target.mkdir(exist_ok=True)
    for name in [refs["Moc"], *refs["Textures"]]:
        copyfile(work / name, target / name)
    names = [entry["File"] for entry in refs["Expressions"]]
    names.extend(entry["File"] for group in refs["Motions"].values() for entry in group)
    for name in names:
        (target / name).parent.mkdir(exist_ok=True)
        copyfile(V8 / "runtime" / name, target / name)
    tracking.dump(target / (ROOT.name + ".model3.json"), model)
    return target


def controls(runtime):
    refs = tracking.read(next(runtime.glob("*.model3.json")))["FileReferences"]
    presets = [{}]
    for entry in refs["Expressions"]:
        settings = tracking.read(runtime / entry["File"])
        presets.append({item["Id"]: item["Value"] for item in settings["Parameters"]})
    return presets


def angle_sheet(art, old, new):
    page = Image.new("RGB", (1250, 933), BG)
    draw = ImageDraw.Draw(page)
    label(draw, 16, 10, "瀬尾凪　顔向き原画v2・試作v8・試作v9", 28)
    label(draw, 16, 46, "5方向を同じ画角で比較", 18)
    for y, heading in ((93, "原画v2"), (295, "試作v8"), (497, "試作v9"), (699, "重ね合わせ")):
        label(draw, 10, y + 4, heading, 15)
    for i, (ref, before, after) in enumerate(zip(art, old, new, strict=True)):
        x = 104 + i * 225
        label(draw, x + 81, 69, f"{ANGLES[i]:+d}°", 17)
        for y, frame in ((93, ref), (295, before), (497, after)):
            page.paste(tile(frame, HEAD, 214), (x, y))
        overlay = hair_overlay(ref, after, hair_color(ref), hair_color(after))
        page.paste(overlay.resize((214, 186), Image.Resampling.LANCZOS), (x, 699))
    label(draw, 14, 898, "下段は原画とv9　青緑は原画の髪外縁　朱はv9の髪外縁　　" + CREDIT, 15)
    page.save(OUT / "five-angle-v8-v9-original-overlay.png", optimize=True)


def front_sheet(old, new):
    page = Image.new("RGB", (1128, 761), BG)
    draw = ImageDraw.Draw(page)
    label(draw, 16, 8, "瀬尾凪　正面の表情　原画v2・試作v8・試作v9", 28)
    for y, heading in ((79, "原画v2"), (300, "試作v8"), (521, "試作v9")):
        label(draw, 12, y + 4, heading, 16)
    for i, (name, stem) in enumerate(zip(EXPRESSIONS, EXPRESSION_ART, strict=True)):
        x = 104 + i * 253
        label(draw, x + 3, 51, name, 17)
        k = i * len(ANGLES) + ANGLES.index(0)
        for y, pic in ((79, face_art(stem)), (300, Image.fromarray(old[k])), (521, Image.fromarray(new[k]))):
            page.paste(tile(pic, (258, 90, 389, 201), 245), (x, y))
    label(draw, 16, 734, CREDIT, 14)
    page.save(OUT / "front-expressions-v8-v9-original.png", optimize=True)


def motion(presets):
    result = []
    for i in range(132):
        t = i / 131
        yaw = -16 * math.sin(2 * math.pi * t)
        result.append((tracking.row(ParamAngleX=yaw), "正面 → 左右 → 正面　通常顔"))
    for i in range(72):
        t = i / 71
        amount = min(1, t * 4, (1 - t) * 4)
        result.append((tracking.row(**{k: val * amount for k, val in presets[2].items()}),
                       "正面　静かに驚く"))
    for i in range(90):
        t = i / 89
        yaw = -16 * math.sin(2 * math.pi * t)
        blink = min(1, abs(i - 22) / 5, abs(i - 67) / 5)
        result.append((tracking.row(ParamAngleX=yaw, ParamEyeLOpen=blink, ParamEyeROpen=blink,
                                    ParamEyeBallX=.55 * math.sin(4 * math.pi * t),
                                    ParamMouthOpenY=.65 * abs(math.sin(8 * math.pi * t)),
                                    ParamMouthSmile=.58),
                       "左右を向きながら　まばたき・視線・口の開閉"))
    return result


def movie(old, new, trace):
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
               "-pixel_format", "rgb24", "-video_size", "1040x608", "-framerate", "30", "-i", "-",
               "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
               str(OUT / "v8-v9-face-comparison.mp4")]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for before, after, (row, heading) in zip(old, new, trace, strict=True):
            page = Image.new("RGB", (1040, 608), BG)
            draw = ImageDraw.Draw(page)
            label(draw, 15, 10, heading, 26)
            label(draw, 850, 16, f"角度X {row['ParamAngleX']:+.1f}°", 17)
            for x, name, arr in ((18, "試作v8", before), (532, "試作v9", after)):
                label(draw, x, 52, name, 22)
                page.paste(tile(Image.fromarray(arr), (218, 40, 428, 254), 490), (x, 84))
            label(draw, 16, 586, CREDIT, 14)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("The comparison video could not be encoded")


def extrema(frame):
    y, x = np.where(np.any(frame != (244, 245, 248), axis=2))
    return {"pixels": len(x), "width": int(np.ptp(x) + 1) if len(x) else 0,
            "height": int(np.ptp(y) + 1) if len(y) else 0}


def contour_x(image, x, y, entering):
    # Read the skin/ink crossing nearest the annotated left or right contour.
    values = np.asarray(image, dtype=np.float64)[y, x-6:x+7, 0]
    if not entering:
        values = values[::-1]
    candidates = np.flatnonzero((values[:-1] < 150) & (values[1:] >= 150))
    if not len(candidates):
        raise RuntimeError(f"Could not read face outline at {x},{y}")
    k = min(candidates, key=lambda i: abs(i-6))
    offset = k + (150-values[k])/(values[k+1]-values[k]) - 6
    return x + offset * (1 if entering else -1)


def report(art, before, after, eyes, mouth):
    hair = []
    faces = tracking.read(V8 / "preview" / "five-angle-original-measurements.json")
    for angle, ref, old, new, face in zip(ANGLES, art, before, after, faces, strict=True):
        edges = [hair_edges(hair_color(im)) for im in (ref, old, new)]
        errors = [sum(abs(a - b) for y in edges[0] for a, b in zip(edges[0][y], side[y], strict=True))
                  for side in edges[1:]]
        landmarks = [value["v8_xy"] for value in face["contour"].values()]
        pixel_deltas = []
        for x, y in landmarks:
            a = np.asarray(old.crop((x - 2, y - 1, x + 3, y + 2)), dtype=np.int16)
            b = np.asarray(new.crop((x - 2, y - 1, x + 3, y + 2)), dtype=np.int16)
            pixel_deltas.append(int(np.abs(a - b).max()))
        shift = [
            round(contour_x(new, *point, entering=i % 2 == 0) -
                  contour_x(old, *point, entering=i % 2 == 0), 2)
            for i, point in enumerate(landmarks[:4])
        ]
        hair.append({"angle_x": angle, "cheek_jaw_delta_x_px": shift, "outer_hair_edges_by_y": dict(zip(("art", "v8", "v9"), edges)),
                     "outer_hair_abs_error_sum_px": dict(zip(("v8", "v9"), errors)),
                     "cheek_jaw_chin_sample_max_rgb_delta": pixel_deltas})
    controls_report = []
    for i, angle in enumerate(ANGLES):
        closed, half, opened = [extrema(frame) for frame in eyes[i*3:i*3+3]]
        if closed["pixels"] or not 0 < half["pixels"] < opened["pixels"]:
            raise RuntimeError(f"Sclera/iris opacity check failed at {angle:+d}")
        controls_report.append({"angle_x": angle, "eyes_closed_half_open": [closed, half, opened]})
    mouth_info = dict(zip(("v8", "v9"), (extrema(f) for f in mouth), strict=True))
    tracking.dump(OUT / "face-verification.json", {
        "directions": hair, "eyes_isolated": controls_report, "front_surprise_mouth": mouth_info,
        "outline_method": "Skin-to-ink crossings at cheeks/jaw, plus RGB samples around all five landmarks.",
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    work = args.work.resolve()
    OUT.mkdir(exist_ok=True)
    runtime = package(work)
    presets = controls(runtime)

    def render_at(runtime_dir, rows, name):
        return tracking.render(runtime_dir, rows, work, work, args.cubism, name)

    rows = [tracking.row(ParamAngleX=x, **e) for e in presets for x in ANGLES]
    old = render_at(V8 / "runtime", rows, "v9-audit-v8")
    new = render_at(runtime, rows, "v9-audit-v9")
    art = [audit.aligned_reference(stem) for stem in audit.STEMS]
    old_idle, new_idle = [[Image.fromarray(f) for f in samples[:len(ANGLES)]] for samples in (old, new)]
    angle_sheet(art, old_idle, new_idle)
    front_sheet(old, new)
    checks = [
        tracking.row(ParamAngleX=x, ParamEyeLOpen=e, ParamEyeROpen=e, ParamEyeBallX=.65,
                     ParamEyeBallY=-.51, ParamMouthOpenY=m, ParamMouthSmile=.65)
        for x in ANGLES for e, m in ((0, 0), (.5, .38), (1, .83))
    ]
    def isolated(runtime_dir, poses, name, layer):
        existing = os.environ.get("JAVA_TOOL_OPTIONS")
        os.environ["JAVA_TOOL_OPTIONS"] = f"{existing or ''} -Dlayer={layer}".strip()
        try:
            return render_at(runtime_dir, poses, name)
        finally:
            if existing is None:
                del os.environ["JAVA_TOOL_OPTIONS"]
            else:
                os.environ["JAVA_TOOL_OPTIONS"] = existing

    eyes = isolated(runtime, checks, "v9-eye-opacity", "(Sclera|Iris).*")
    surprise = [tracking.row(**presets[2])]
    mouth = [isolated(folder, surprise, name, "Mouth")[0]
             for folder, name in ((V8 / "runtime", "v8-mouth-only"), (runtime, "v9-mouth-only"))]
    report(art, old_idle, new_idle, eyes, mouth)
    if not args.quick:
        trace = motion(presets)
        rows = [row for row, _ in trace]
        movie(render_at(V8 / "runtime", rows, "v9-motion-v8"),
              render_at(runtime, rows, "v9-motion-v9"), trace)


if __name__ == "__main__":
    main()
