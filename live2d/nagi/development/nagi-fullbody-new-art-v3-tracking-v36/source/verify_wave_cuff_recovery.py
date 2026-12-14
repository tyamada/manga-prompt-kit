"""Verify the hand and cuff against wave-04 at the fixed comparison angle."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
V28_SOURCE = ROOT.with_name(ROOT.name.removesuffix("36") + "28") / "source"
sys.path.insert(0, str(V28_SOURCE))
from verify_wave_upper_sleeve import (ART_COLOR, BACKGROUND, CROP, FPS, FRAMES,
    INK, MODEL_COLOR, body_image, core_frames, exterior, hand, model_mask, outline,
    overlay, pair_measures)

PEAK = 51
CUFF = (199, 298, 225, 322)
FINGERS = (162, 221, 241, 273)
SHOULDER = (248, 205, 306, 289)
ZOOM = (192, 278, 254, 334)


def masks_for_fingers(reference, rendered):
    masks = []
    for frame in (reference, *rendered):
        skin = np.zeros(frame.shape[:2], dtype=bool)
        skin[157:395, 43:250] = hand(frame)[0]
        masks.append(skin)
    return masks


def shoulder_difference(a, b, box):
    x0, y0, x1, y1 = box
    first, second = (f[y0:y1, x0:x1].astype("int16") for f in (a, b))
    mask_difference = model_mask(first) ^ model_mask(second)
    return {"mean_rgb_delta": round(float(np.abs(first - second).mean()), 3),
            "silhouette_mask_pixels_changed": int(np.count_nonzero(mask_difference))}


def seam_angle(frame, x_pair):
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY).astype("float32")
    # The seam is a dark ridge. Take its median height from three
    # neighboring columns at each end, with one fixed search window.
    score = cv2.GaussianBlur(gray, (0, 0), 2.4) - cv2.GaussianBlur(gray, (0, 0), .7)
    y0, y1 = 313, 325
    points = [(x, int(np.median(np.argmax(score[y0:y1, x-1:x+2], axis=0))) + y0)
              for x in x_pair]
    (x0, left_y), (x1, right_y) = points
    angle = np.degrees(np.arctan2(right_y - left_y, x1 - x0))
    return {"points_xy": points, "angle_degrees": round(float(angle), 2)}


def cuff_tones(frame, limits):
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY).astype("float32")
    darkness = cv2.GaussianBlur(gray, (0, 0), 2.4) - cv2.GaussianBlur(gray, (0, 0), .7)
    x0, x1 = limits
    xs = np.arange(x0, x1 + 1, 2)
    rows = np.argmax(darkness[315:324, xs], axis=0) + 315
    face = np.median(frame[310:315, x0+4:x1-3], axis=(0, 1))
    core = gray[rows, xs]
    outer = np.maximum(gray[rows-2, xs] - gray[rows-1, xs], gray[rows-1, xs] - core)
    inner = np.maximum(gray[rows+2, xs] - gray[rows+1, xs], gray[rows+1, xs] - core)
    slope = round(float(((outer + inner) * .5).mean()), 2)
    return {"seam_core_luma_mean": round(float(core.mean()), 2),
            "seam_edge_slope": slope,
            "seam_local_darkness_mean": round(float(darkness[rows, xs].mean()), 2),
            "front_fabric_median_rgb": face.tolist()}


def frame_sheets(art, before, after, out):
    headline = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 19)
    small = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 15)
    reference = outline(art)
    chart = Image.new("RGB", (1452, 1035), BACKGROUND)
    d = ImageDraw.Draw(chart)
    d.text((15, 8), "あいさつの戻り 1.57〜1.97秒｜原画04とv36の輪郭", font=headline, fill=INK)
    d.text((15, 35), "原画04は1.70秒の照合姿勢。他のコマは戻りの軌道を同じ画角で表示。", font=small, fill=INK)
    d.text((900, 35), "紫：原画04", font=small, fill=ART_COLOR)
    d.text((1040, 35), "青：v36", font=small, fill=MODEL_COLOR)
    for index, frame in enumerate(FRAMES):
        x = 12 + index % 5 * 286
        y = 65 + index // 5 * 315
        d.text((x + 4, y), f"{frame/FPS:.2f}秒", font=headline, fill=INK)
        chart.paste(overlay(art, after[frame], reference), (x, y + 28))
    d.text((15, 1004), "瀬尾凪 / こまいろ日和・CC BY 4.0　Cubism Core・30 fps", font=small, fill=INK)
    chart.save(out / "wave-04-overlays-157-197.jpg", quality=95)

    panel = Image.new("RGB", (814, 271), BACKGROUND)
    d = ImageDraw.Draw(panel)
    d.text((12, 8), "1.70秒｜袖口下端の縫い目の縁", font=headline, fill=INK)
    x0, y0, x1, y1 = ZOOM
    rx, ry = CROP[:2]
    pictures = [(label, Image.fromarray(frame).crop(ZOOM)) for label, frame in
                (("原画04", art), ("v35", before[PEAK]), ("v36", after[PEAK]))]
    pictures.append(("原画04 / v36", overlay(art, after[PEAK], reference).crop(
        (x0-rx, y0-ry, x1-rx, y1-ry))))
    for index, (label, picture) in enumerate(pictures):
        x = 12 + 201 * index
        d.text((x + 3, 40), label, font=headline, fill=INK)
        panel.paste(picture.resize((184, 164), Image.Resampling.LANCZOS), (x, 70))
    d.text((15, 245), "瀬尾凪 / こまいろ日和・CC BY 4.0", font=small, fill=INK)
    panel.save(out / "wave-04-cuff-recovery-detail.jpg", quality=96)


def main(work):
    out = ROOT / "preview"
    art = np.asarray(body_image("wave-04")[0])
    a, b = (core_frames(work / f"wave-entry-{v}.rgb") for v in ("v35", "v36"))
    rendered = [a[PEAK], b[PEAK]]
    art_skin, *skin = masks_for_fingers(art, rendered)
    art_edge, *edges = [exterior(model_mask(frame)) for frame in (art, *rendered)]
    before_after = {}
    for version, finger_mask, edge in zip(("v35", "v36"), skin, edges, strict=True):
        before_after[version] = {"finger_skin": pair_measures(art_skin, finger_mask, FINGERS),
                                 "cuff_outline": pair_measures(art_edge, edge, CUFF)}
    frames = []
    for i in FRAMES:
        m0, c0, w0 = hand(a[i])
        m1, c1, w1 = hand(b[i])
        frames.append({"frame": i, "v35_hand_xy": c0, "v36_hand_xy": c1,
                       "v35_wrist_xy": w0, "v36_wrist_xy": w1,
                       "hand_center_delta_px": round(float(np.linalg.norm(np.subtract(c0, c1))), 2),
                       "hand_mask_iou_pct": round(100 * (m0 & m1).sum() / (m0 | m1).sum(), 3),
                       "wrist_delta_px": round(float(np.linalg.norm(np.subtract(w0, w1))), 2),
                       "shoulder": shoulder_difference(a[i], b[i], SHOULDER)})
    assert max(v["wrist_delta_px"] for v in frames) <= .5
    assert max(v["hand_center_delta_px"] for v in frames) <= .5
    assert max(v["shoulder"]["mean_rgb_delta"] for v in frames) <= 1
    assert max(v["shoulder"]["silhouette_mask_pixels_changed"] for v in frames) <= 3
    cuff_rows = range(299, 314)
    profile = {}
    for version, mask in zip(("v35", "v36"), edges, strict=True):
        left = [int(np.flatnonzero(mask[y, 198:228])[0]) + 198 for y in cuff_rows]
        profile[version] = {"x_px": left,
                            "max_row_step_px": int(np.abs(np.diff(left)).max()),
                            "max_row_bend_px": int(np.abs(np.diff(left, n=2)).max())}
    assert profile["v36"]["max_row_step_px"] <= profile["v35"]["max_row_step_px"]
    seam = {"art04": seam_angle(art, (210, 230)),
            "v35": seam_angle(a[PEAK], (214, 232)),
            "v36": seam_angle(b[PEAK], (214, 232))}
    assert seam["v36"] == seam["v35"]
    tones = {"art04": cuff_tones(art, (210, 230)),
             "v35": cuff_tones(a[PEAK], (214, 232)),
             "v36": cuff_tones(b[PEAK], (214, 232))}
    before_tone, after_tone = tones["v35"], tones["v36"]
    assert abs(after_tone["seam_core_luma_mean"] - before_tone["seam_core_luma_mean"]) <= 2
    assert abs(after_tone["seam_local_darkness_mean"] - before_tone["seam_local_darkness_mean"]) <= 2
    art_slope = tones["art04"]["seam_edge_slope"]
    assert abs(after_tone["seam_edge_slope"] - art_slope) < abs(
        before_tone["seam_edge_slope"] - art_slope)
    art_rgb = tones["art04"]["front_fabric_median_rgb"]
    gaps = {version: round(float(np.mean(np.abs(np.subtract(values["front_fabric_median_rgb"],
                art_rgb)))), 2) for version, values in tones.items()}
    assert tones["v36"]["front_fabric_median_rgb"] == tones["v35"]["front_fabric_median_rgb"]
    front_box = (218, 310, 229, 315)
    x0, y0, x1, y1 = front_box
    front_a, front_b = (f[PEAK, y0:y1, x0:x1].astype("int16") for f in (a, b))
    front_delta = int(np.abs(front_a - front_b).max())
    assert front_delta <= 1
    record = {"fps": FPS, "original_frame": PEAK, "finger_box_xyxy": FINGERS,
              "cuff_left_edge_rows": list(cuff_rows), "cuff_left_edge": profile,
              "lower_cuff_seam": seam, "cuff_tones": tones,
              "front_fabric_rgb_gap_from_art": gaps,
              "front_fabric_box_xyxy": front_box, "front_fabric_max_rgb_delta": front_delta,
              "cuff_box_xyxy": CUFF, "shoulder_box_xyxy": SHOULDER,
              "frame_51_regions": before_after, "return_frames": frames}
    frame_sheets(art, a, b, out)
    (out / "wave-04-cuff-recovery-verification.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    main(p.parse_args().work)
