"""Render the fixed Phase 2.5 baseline and compare approved Nagi drawings."""
import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
TRACKING = "nagi-fullbody-new-art-v3-tracking-v"
V19 = DEV / (TRACKING + "19")
RUNTIME = V19 / "runtime"
AUDIT = DEV / (TRACKING + "5-art-audit")
sys.path.insert(0, str(V19 / "source"))
from verify_v19 import keys, previous, read
sys.path.insert(0, str(AUDIT))
from compare_originals import annotated_body, body_image, face_art, face_inputs, model_mask
from prepare_turn_art import get_art, palette

BG = (244, 245, 248)
FPS = 30
REGIONS = {
    "head": (232, 30, 414, 204),
    "performing_arm_side": (48, 205, 267, 500),
    "skirt": (188, 379, 465, 621),
    "shoes": (220, 878, 426, 932),
}
MOTIONS = {"wave": "あいさつ", "explain": "説明", "bow": "お礼", "shift": "左右の重心移動"}
FACE = (229, 37, 426, 245)
NECK = (280, 175, 366, 234)
def mask_edge(mask):
    mask = mask.astype("uint8")
    return (mask ^ cv2.erode(mask, np.ones((3, 3), np.uint8))) > 0


def exterior(mask):
    contours, _ = cv2.findContours(mask.astype("uint8"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros(mask.shape, dtype="uint8")
    cv2.drawContours(filled, [c for c in contours if cv2.contourArea(c) >= 8],
                     -1, 1, thickness=cv2.FILLED)
    return filled > 0


def pair_measures(ref, model, box=None):
    a, b = mask_edge(ref), mask_edge(model)
    distance_a = cv2.distanceTransform((~a).astype("uint8"), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    distance_b = cv2.distanceTransform((~b).astype("uint8"), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    if box is not None:
        x0, y0, x1, y1 = box
        area = np.s_[y0:y1, x0:x1]
        ref, model, a, b, distance_a, distance_b = (
            v[area] for v in (ref, model, a, b, distance_a, distance_b))
    union = int(np.count_nonzero(ref | model))
    if not union or not a.any() or not b.any():
        return {"iou_pct": None, "edge_mean_px": None, "edge_p95_px": None, "edge_max_px": None}
    delta = np.r_[distance_a[b], distance_b[a]]
    return {"iou_pct": round(np.count_nonzero(ref & model) / union * 100, 2),
            "edge_mean_px": round(float(delta.mean()), 2),
            "edge_p95_px": round(float(np.percentile(delta, 95)), 2),
            "edge_max_px": round(float(delta.max()), 2)}


def foot(mask, x0, x1):
    ys, xs = np.where(mask[835:, x0:x1])
    bottom = ys.max()
    return [float(np.median(xs[ys >= bottom - 2]) + x0), int(bottom + 835)]


def box_crop(image, box, height):
    x0, y0, x1, y1 = box
    width = round(height * (x1 - x0) / (y1 - y0))
    return image.crop(box).resize((width, height), Image.Resampling.LANCZOS)


def sheet(items, box, height, cols, title, dest, labels="原画 / v19 / 重ね合わせ"):
    font = lambda n: ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", n)
    tile_width = round(height * (box[2] - box[0]) / (box[3] - box[1]))
    stride_x, stride_y = 3 * (tile_width + 7) + 8, height + 48
    page = Image.new("RGB", (stride_x * cols, stride_y * math.ceil(len(items) / cols) + 54), BG)
    pen = ImageDraw.Draw(page)
    pen.text((12, 8), title, fill="#182b3d", font=font(23))
    pen.text((12, 36), f"{labels}　瀬尾凪 / こまいろ日和　CC BY 4.0",
             fill="#182b3d", font=font(12))
    for i, (caption, pictures) in enumerate(items):
        x, y = 6 + (i % cols) * stride_x, 57 + i//cols * stride_y
        pen.text((x, y), caption, fill="#182b3d", font=font(16))
        for k, picture in enumerate(pictures):
            page.paste(box_crop(picture, box, height), (x + k * (tile_width + 7), y + 25))
    page.save(dest, quality=91, subsampling=0)


def main(args):
    args.scratch.mkdir(parents=True, exist_ok=True)
    cv2.setNumThreads(2)
    out = ROOT / "baseline"
    out.mkdir(exist_ok=True)
    render = lambda rows, name: previous.preview_runtime.render(
        RUNTIME, rows, args.scratch, args.classes, args.cubism, "phase25-" + name)
    key_samples = read(AUDIT / "preview/comparison.json")["pose_samples"]
    files = {k: read(RUNTIME / "motions" / (k + ".motion3.json")) for k in MOTIONS}
    references = list(get_art())
    face_specs = face_inputs()
    presets = keys(RUNTIME)
    body_rows, spans = [], {}
    for motion, data in files.items():
        duration = data["Meta"]["Duration"]
        start = len(body_rows)
        for frame in range(math.ceil(duration * FPS) + 2):
            clock = min(duration, frame / FPS)
            body_rows.append(previous.row(**{
                c["Id"]: previous.preview_runtime.sample(c, clock) for c in data["Curves"]}))
        spans[motion] = (start, len(body_rows))
    body = render(body_rows, "body")
    body_masks = [exterior(model_mask(frame)) for frame in body]
    report = {"baseline_commit": "c4eac15", "canvas": [640, 960], "fps": FPS,
              "body_registration": {"source_size": [640,1024], "scale": .9375, "translation_px": [20, 0]},
              "key_samples": [], "motion_sweeps": {}, "expressions": [], "angles": []}
    tiles = {k: [] for k in ("idle", *MOTIONS)}
    seen = {}
    for sample in key_samples:
        key, index = sample["motion"], sample["frame"]
        seen[key] = seen.get(key, 0) + 1
        art_id = "idle" if key == "idle" else f"{key}-{seen[key]:02}"
        curr = body[spans.get(key, (0, 0))[0] + index]
        art, alpha = body_image(art_id)
        alpha = exterior(alpha)
        silhouette = body_masks[spans.get(key, (0, 0))[0] + index]
        regions = {n: pair_measures(alpha, silhouette, b) for n, b in REGIONS.items()}
        report["key_samples"].append({"reference": art_id, "frame": index,
            "seconds": round(index/FPS, 3), "pose": float(body_rows[spans.get(key, (0, 0))[0]+index]["ParamNagiTrackingFrame"]),
            "silhouette": pair_measures(alpha, silhouette), "regions": regions})
        caption = f"{art_id}  {index/FPS:.2f}秒"
        tiles[key].append((caption, (art, Image.fromarray(curr),
                                     annotated_body(art, Image.fromarray(curr), alpha, silhouette))))
    for key, (start,end) in spans.items():
        clip = body[start:end]
        first = body_masks[start]
        anchor = np.array([foot(first, 220, 322), foot(first, 322, 426)])
        drift = np.zeros((2, 2))
        for m in body_masks[start:end]:
            poses = np.array([foot(m,220,322), foot(m,322,426)])
            drift = np.maximum(drift, abs(poses-anchor))
        report["motion_sweeps"][key] = {"frames": len(clip), "foot_xy_drift_px": drift.tolist(),
                                       "returns_to_identical_idle": bool(np.array_equal(clip[0],clip[-1]))}
        sheet((tiles["idle"] if key == "wave" else []) + tiles[key], (84, 34, 556, 933), 331,
              2, f"全身原画v3 と v19　{MOTIONS[key]}", out / f"{key}.jpg")

    wave_origin, _ = spans["wave"]
    art, alpha = body_image("wave-03")
    alpha = exterior(alpha)
    indices = range(30, 49)
    scores = {i: pair_measures(alpha, body_masks[wave_origin+i], REGIONS["performing_arm_side"])
              for i in indices}
    closest = min(indices, key=lambda i: scores[i]["edge_mean_px"])
    report["wave_03_time_check"] = {"comparison_frame": 30, "nearest_tested_frame": closest,
        "candidate_frames": [30,48], "arm_metrics": scores,
        "reason_for_check": "The prior comparison time started to precede the raised-arm pose."}
    probes = []
    for i in sorted({30, 36, 41, 45, 48, closest}):
        pic = Image.fromarray(body[wave_origin+i])
        probes.append((f"原画03と {i/FPS:.2f}秒",
            (art,pic,annotated_body(art,pic,alpha,body_masks[wave_origin+i]))))
    sheet(probes, (91,100,369,462), 220, 2, "あいさつ03　姿勢時刻の調査", out/"wave-03-time-check.jpg")

    # Use v19's expression definitions when the drawing depicts an accepted expression.
    linked = {"thinking": "少し考える", "surprise": "静かに驚く", "relieved": "安心して笑う"}
    inputs = []
    for name, label, overrides in face_specs:
        primary = next((v for k, v in linked.items() if name.startswith(k + "-")), None)
        if primary:
            strength = .5 if name.endswith("-50") else 1
            values = {k: v*strength for k,v in presets[primary].items()}
            if name == "relieved-speaking":
                values.update(ParamMouthOpenY=.48, ParamMouthForm=.18)
        else:
            values = overrides
        inputs.append((name,label,values))
    for name in ("微笑む", "少し困る"):
        inputs.append((None, name, presets[name]))
    dirs = {a: rgb for a,rgb,_ in references}
    angle_tests = sorted(set(dirs) | {-11.89,-11.43,-9.75,9.75,11.43,11.89})
    face_rows = [previous.row(**values) for _,_,values in inputs]
    face_rows += [previous.row(ParamAngleX=a) for a in angle_tests]
    faces = render(face_rows, "face")
    face_tiles, angle_tiles, probe_tiles = [], [], []
    for i,(name,label,values) in enumerate(inputs):
        pic = Image.fromarray(faces[i])
        art = face_art(name) if name else face_art("neutral")
        face_tiles.append((label if name else label + "（通常顔参照）", (art,pic,Image.blend(art,pic,.5))))
        item = {"reference": name, "label": label, "inputs": values}
        if name:
            item["mean_absolute_rgb_in_face_box"] = round(float(np.abs(
                np.asarray(art.crop((266,103,382,194)),dtype="int16") -
                np.asarray(pic.crop((266,103,382,194)),dtype="int16")).mean()), 2)
        report["expressions"].append(item)
    sheet(face_tiles, (246,50,401,210), 130, 3, "表情・まばたき・視線・口形", out/"expressions.jpg")
    for i,a in enumerate(angle_tests):
        frame = faces[len(inputs)+i]
        model = Image.fromarray(frame)
        if a in dirs:
            rgb = dirs[a]
            art = Image.fromarray(rgb)
            ref_skin, ref_hair = palette(rgb)
            model_skin, model_hair = palette(frame)
            report["angles"].append({"angle_x": a, "reference": True,
                "visible_face_skin": pair_measures(ref_skin, model_skin, (265,92,378,192)),
                "hair_in_head_crop": pair_measures(ref_hair, model_hair, FACE),
                "visible_neck_skin": pair_measures(ref_skin, model_skin, NECK)})
            angle_tiles.append((f"角度X {a:+g}°", (art,model,Image.blend(art,model,.5))))
        else:
            low = max(k for k in dirs if k<a)
            high = min(k for k in dirs if k>a)
            report["angles"].append({"angle_x": a, "reference": False, "neighbors": [low,high]})
            probe_tiles.append((f"角度X {a:+g}° （両端は近い原画）",
                                 (Image.fromarray(dirs[low]),model,Image.fromarray(dirs[high]))))
    sheet(angle_tiles, FACE, 163, 2, "顔向きの基準5方向と中間4方向", out/"angles.jpg")
    sheet(probe_tiles, FACE, 143, 2, "指摘の中間角度", out/"angle-probes.jpg")
    (out / "measurements.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    main(parser.parse_args())
