"""Render and compare Nagi v112 with the registered production drawings."""
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

repo, scratch, registration, classes, cubism, output = map(Path, sys.argv[2:])
dev = repo / "live2d/nagi/development"
prefix = "nagi-fullbody-new-art-v3-tracking-v"
runtime = dev / f"{prefix}112/runtime"
sys.path.insert(0, str(dev / f"{prefix}109/art-comparison/source"))
sys.path.insert(0, str(dev / "nagi-fullbody-phase-2-5/source"))
import compare as audit
from audit_expressions_v77 import STYLES, expression_inputs, timeline, rgb_difference, FEATURES
from compare_baseline import face_art, keys, previous

FPS = 30
ANGLES = tuple(range(-16, 17, 4))
FACE = (209, 35, 442, 264)
FACE_CLOSE = (252, 95, 391, 196)
BODY = (55, 31, 572, 936)
SIZE = (1440, 760)
BKG = "#f4f6f8"
INK = "#17273a"
cv2.setNumThreads(2)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def render():
    rows, index = [], {}
    for key in audit.NAMES:
        file = "TurnCheck" if key == "turncheck" else key
        motion = load(runtime / "motions" / f"{file}.motion3.json")
        duration = motion["Meta"]["Duration"]
        count = round(duration * FPS) + 1
        index[key] = {"start": len(rows), "count": count, "duration": duration}
        for frame in range(count):
            values = {curve["Id"]: previous.preview_runtime.sample(curve, min(frame / FPS, duration))
                      for curve in motion["Curves"] if curve["Target"] == "Parameter"}
            rows.append(previous.row(**({"ParamNagiBowEyeClose": 0} | values)))
    index["angles"] = {}
    for angle in ANGLES:
        index["angles"][str(angle)] = len(rows)
        rows.append(previous.row(ParamAngleX=angle, ParamNagiBowEyeClose=0))
    presets = keys(runtime)
    specs = expression_inputs(presets)
    index["expression_samples"] = len(rows)
    rows.extend(previous.row(**values) for _, _, values in specs)
    index["expression_curves"] = {}
    for style in STYLES:
        start = len(rows)
        inputs = timeline(presets[style])
        rows.extend(inputs)
        index["expression_curves"][style] = [start, len(inputs)]
    index["turn_expressions"] = {}
    for style in STYLES:
        start = len(rows)
        path = [0, -16, 0, 16, 0]
        for frame in range(97):
            key = min(frame // 24, 3)
            time = (frame - key * 24) / 24
            eased = time * time * (3 - 2 * time)
            angle = (1 - eased) * path[key] + eased * path[key + 1]
            rows.append(previous.row(**(presets[style] | {"ParamAngleX": angle})))
        index["turn_expressions"][style] = [start, 97]
    order = dict.fromkeys(key for row in rows for key in row)
    defaults = previous.row()
    rows = [{key: row.get(key, defaults.get(key, 0)) for key in order} for row in rows]
    scratch.mkdir(parents=True, exist_ok=True)
    raw = previous.preview_runtime.render(runtime, rows, scratch, classes, cubism, "v112-art-audit")
    assert len(raw) == len(rows)
    write(scratch / "frame-index.json", index)
    print(f"Rendered {len(raw)} frames", flush=True)


def labeled(canvas, point, caption, size=22):
    ImageDraw.Draw(canvas).text(point, caption, font=audit.font(size), fill=INK)


def compare_panel(title, subtitle, art, model, box, close=None, exact=True):
    canvas = Image.new("RGB", SIZE, BKG)
    labeled(canvas, (26, 15), title, 31)
    labeled(canvas, (27, 56), subtitle, 19)
    width = 460
    for i, (image, label) in enumerate(zip(
            (art, model, None if art is None or not exact else Image.blend(art, model, .5)),
            ("原画", "凪 v112（Cubism Core）", "重ね合わせ（50%ずつ）" if exact else "現在フレームの拡大"), strict=True)):
        x = 24 + i * 477
        labeled(canvas, (x, 93), label)
        if image is None and i == 0:
            labeled(canvas, (x, 175), "この姿勢の専用原画なし", 18)
        elif image is not None or (i == 2 and not exact):
            crop = close if i == 2 and not exact and close else box
            picture = (image if image is not None else model).crop(crop)
            picture.thumbnail((width, 582), Image.Resampling.LANCZOS) if picture.height > 582 else None
            if picture.width < width and picture.height < 582:
                scale = min(width / picture.width, 582 / picture.height)
                picture = picture.resize((round(picture.width*scale), round(picture.height*scale)), Image.Resampling.LANCZOS)
            canvas.paste(picture, (x + (width - picture.width)//2, 130 + (582 - picture.height)//2))
    labeled(canvas, (27, 725), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 16)
    return canvas


def make_movie(path, frames):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{SIZE[0]}x{SIZE[1]}", "-r", str(FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for panel, hold in frames:
            data = panel.tobytes()
            for _ in range(hold):
                proc.stdin.write(data)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f"Could not encode {path.name}")


def model_image(raw, at):
    return Image.fromarray(raw[at])


def motion_refs(key, timed):
    refs = []
    if key != "turncheck":
        refs.append((0, "待機原画", audit.body_image("idle")[0], "v3"))
        for i, frame in enumerate(audit.MAIN[key], 1):
            refs.append((frame, f"全身原画v3 {i:02}", audit.body_image(f"{key}-{i:02}")[0], "v3"))
    for item in timed:
        if item["key"] == key:
            frame = item["frame"]
            art = Image.open(registration/f"{key}-{frame:03}-registered.png").convert("RGB")
            refs.append((frame, "時刻指定原画", art, "timed"))
    return sorted(refs, key=lambda row: row[0])


def motions(raw, index, report):
    timed = load(dev / f"{prefix}85/motion-art/frames.json")["frames"]
    report["motions"], report["motion_samples"] = {}, []
    for key, name in audit.NAMES.items():
        spec = index[key]
        box = FACE if key == "turncheck" else BODY
        regions = audit.HEAD_REGIONS if key == "turncheck" else audit.BODY_REGIONS
        refs = motion_refs(key, timed)
        report["motions"][key] = audit.motion_audit(raw, index, key)
        sequence = raw[spec["start"]:spec["start"]+spec["count"]]
        # Frame-to-frame RGB ranking locates abrupt-looking changes for manual review.
        x0, y0, x1, y1 = audit.DETAILS[key]
        roi = sequence[:, y0:y1, x0:x1].astype(np.int16)
        changes = np.abs(np.diff(roi, axis=0)).mean(axis=(1, 2, 3))
        report["motions"][key]["largest_adjacent_changes"] = [
            {"frame": int(i)+1, "s": round((int(i)+1)/FPS, 3), "rgb_mae": round(float(changes[i]), 3)}
            for i in np.argsort(changes)[-5:][::-1]]
        for frame, label, ref, kind in refs:
            current = model_image(raw, spec["start"] + frame)
            report["motion_samples"].append({
                "motion": key, "frame": frame, "s": round(frame/FPS, 3), "art": label, "kind": kind,
                "silhouette": audit.stat(ref, current, box),
                "regions": {k: audit.stat(ref, current, b) for k, b in regions.items()},
            })
        def frames():
            for i in range(spec["count"]):
                frame,label,art,_ = min(refs, key=lambda r: (abs(r[0] - i), r[-1] != "timed"))
                current = model_image(raw, spec["start"] + i)
                tag = "同時刻の照合" if i == frame else "近い姿勢の原画を参照"
                yield compare_panel(f"{name}　{i/FPS:.2f}秒（F{i:03}）",
                    f"{label}：{frame/FPS:.2f}秒　{tag}", art, current, box,
                    audit.DETAILS[key], i == frame), (15 if i in (0, spec["count"]-1) else 1)
            for frame, label, art, _ in refs:
                current = model_image(raw, spec["start"] + frame)
                yield compare_panel(f"{name}　照合点 {frame/FPS:.2f}秒（F{frame:03}）",
                    label, art, current, audit.DETAILS[key]), 26
        make_movie(output / f"{key}-v112.mp4", frames())


def expressions(raw, index, report):
    presets = keys(runtime)
    specs = expression_inputs(presets)
    report["expressions"] = []
    for i, (name, label, _) in enumerate(specs):
        art = face_art(name) if name else None
        current = raw[index["expression_samples"] + i]
        report["expressions"].append({"art": name, "label": label,
            "video_time_s": round(i*1.2, 2),
            "region_rgb_mae": {k: rgb_difference(np.asarray(art), current, b)
                               for k, b in FEATURES.items()} if art else None})
    def frames():
        for i,(name,label,_) in enumerate(specs):
            art = face_art(name) if name else None
            current = model_image(raw, index["expression_samples"]+i)
            caption = "表情原画v2・対応姿勢" if name else "モデルの動作確認"
            yield compare_panel(f"表情・顔パーツ　{label}", caption, art, current,
                                FACE_CLOSE, exact=bool(name)), 36
        for name in STYLES:
            start,count=index["expression_curves"][name]
            for i in range(count):
                yield compare_panel(f"表情の遷移　{name}　{i/FPS:.2f}秒",
                    "表情の入り → まばたき・視線・口の開閉 → 通常顔", None,
                    model_image(raw,start+i), FACE_CLOSE, FACE_CLOSE, False), 1
    make_movie(output / "expressions-v112.mp4", frames())


def directions(raw, index, report):
    arts = {angle: Image.fromarray(ref) for angle, ref, _ in audit.get_art()}
    report["angles"] = []
    for i,angle in enumerate(ANGLES):
        ref=arts[angle]
        current=model_image(raw,index["angles"][str(angle)])
        report["angles"].append({"angle_x_deg": angle, "video_time_s": round(i*1.5, 2),
             "silhouette": audit.stat(ref,current, FACE),
             "regions": {k: audit.stat(ref,current,b) for k,b in audit.HEAD_REGIONS.items()}})
    def frames():
        for angle in ANGLES:
            yield compare_panel(f"通常顔　顔の角度X {angle:+}°", "中間原画・同じ方向" if abs(angle) in (4, 12) else "顔向き原画v2・同じ方向",
                arts[angle], model_image(raw,index["angles"][str(angle)]), FACE), 45
        path=[0,-16,0,16,0]
        for name in STYLES:
            start,count=index["turn_expressions"][name]
            for i in range(count):
                j=min(i//24,3)
                u=(i-j*24)/24
                ease=u*u*(3-2*u)
                angle=(1-ease)*path[j]+ease*path[j+1]
                nearby=min(ANGLES,key=lambda a: abs(a-angle))
                yield compare_panel(f"{name}　顔の角度X {angle:+.1f}°",
                    f"通常顔の原画 {nearby:+}°を形の目安に表示", arts[nearby],
                    model_image(raw,start+i),FACE,FACE_CLOSE,False), 1
    make_movie(output / "face-directions-v112.mp4", frames())


def compare():
    index=load(scratch/"frame-index.json")
    raw=np.memmap(scratch/"v112-art-audit.rgb",mode="r",dtype=np.uint8).reshape(-1,960,640,3)
    output.mkdir(parents=True, exist_ok=True)
    report={"version":"v112","fps":FPS,"camera_px":[640,960]}
    motions(raw,index,report)
    write(output/"measurements.json",report)
    expressions(raw,index,report)
    write(output/"measurements.json",report)
    directions(raw,index,report)
    write(output/"measurements.json",report)


if __name__ == "__main__":
    if sys.argv[1] == "render":
        render()
    else:
        compare()
