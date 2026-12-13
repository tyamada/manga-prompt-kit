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
V28_SOURCE = ROOT.with_name(ROOT.name.removesuffix("32") + "28") / "source"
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


def frame_sheets(art, before, after, out, seam):
    headline = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 19)
    small = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 15)
    reference = outline(art)
    chart = Image.new("RGB", (1452, 1035), BACKGROUND)
    d = ImageDraw.Draw(chart)
    d.text((15, 8), "あいさつの戻り 1.57〜1.97秒｜原画04とv32の輪郭", font=headline, fill=INK)
    d.text((15, 35), "原画04は1.70秒の照合姿勢。他のコマは戻りの軌道を同じ画角で表示。", font=small, fill=INK)
    d.text((900, 35), "紫：原画04", font=small, fill=ART_COLOR)
    d.text((1040, 35), "青：v32", font=small, fill=MODEL_COLOR)
    for index, frame in enumerate(FRAMES):
        x = 12 + index % 5 * 286
        y = 65 + index // 5 * 315
        d.text((x + 4, y), f"{frame/FPS:.2f}秒", font=headline, fill=INK)
        chart.paste(overlay(art, after[frame], reference), (x, y + 28))
    d.text((15, 1004), "瀬尾凪 / こまいろ日和・CC BY 4.0　Cubism Core・30 fps", font=small, fill=INK)
    chart.save(out / "wave-04-overlays-157-197.jpg", quality=95)

    panel = Image.new("RGB", (814, 271), BACKGROUND)
    d = ImageDraw.Draw(panel)
    d.text((12, 8), "1.70秒｜袖口下端の縫い目の傾き", font=headline, fill=INK)
    x0, y0, x1, y1 = ZOOM
    rx, ry = CROP[:2]
    pictures = [(label, Image.fromarray(frame).crop(ZOOM)) for label, frame in
                (("原画04", art), ("v31", before[PEAK]), ("v32", after[PEAK]))]
    pictures.append(("原画04 / v32", overlay(art, after[PEAK], reference).crop(
        (x0-rx, y0-ry, x1-rx, y1-ry))))
    for index, (label, picture) in enumerate(pictures):
        x = 12 + 201 * index
        d.text((x + 3, 40), label, font=headline, fill=INK)
        marked = picture.resize((184, 164), Image.Resampling.LANCZOS)
        if index < 3:
            points = seam[("art04", "v31", "v32")[index]]["points_xy"]
            px = [((u - x0) * 184 / (x1 - x0), (v - y0) * 164 / (y1 - y0))
                  for u, v in points]
            guide = ImageDraw.Draw(marked)
            guide.line(px, fill=MODEL_COLOR, width=1)
            for u, v in px:
                guide.ellipse((u-2, v-2, u+2, v+2), fill=MODEL_COLOR)
        panel.paste(marked, (x, 70))
    d.text((15, 245), "瀬尾凪 / こまいろ日和・CC BY 4.0", font=small, fill=INK)
    panel.save(out / "wave-04-cuff-tilt-detail.jpg", quality=96)


def main(work):
    out = ROOT / "preview"
    art = np.asarray(body_image("wave-04")[0])
    a, b = (core_frames(work / f"wave-entry-{v}.rgb") for v in ("v31", "v32"))
    rendered = [a[PEAK], b[PEAK]]
    art_skin, *skin = masks_for_fingers(art, rendered)
    art_edge, *edges = [exterior(model_mask(frame)) for frame in (art, *rendered)]
    before_after = {}
    for version, finger_mask, edge in zip(("v31", "v32"), skin, edges, strict=True):
        before_after[version] = {"finger_skin": pair_measures(art_skin, finger_mask, FINGERS),
                                 "cuff_outline": pair_measures(art_edge, edge, CUFF)}
    frames = []
    for i in FRAMES:
        m0, c0, w0 = hand(a[i])
        m1, c1, w1 = hand(b[i])
        frames.append({"frame": i, "v31_hand_xy": c0, "v32_hand_xy": c1,
                       "v31_wrist_xy": w0, "v32_wrist_xy": w1,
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
    for version, mask in zip(("v31", "v32"), edges, strict=True):
        left = [int(np.flatnonzero(mask[y, 198:228])[0]) + 198 for y in cuff_rows]
        profile[version] = {"x_px": left,
                            "max_row_step_px": int(np.abs(np.diff(left)).max()),
                            "max_row_bend_px": int(np.abs(np.diff(left, n=2)).max())}
    assert profile["v32"]["max_row_step_px"] <= profile["v31"]["max_row_step_px"]
    seam = {"art04": seam_angle(art, (210, 230)),
            "v31": seam_angle(a[PEAK], (214, 232)),
            "v32": seam_angle(b[PEAK], (214, 232))}
    reference_angle = seam["art04"]["angle_degrees"]
    assert abs(seam["v32"]["angle_degrees"] - reference_angle) < abs(
        seam["v31"]["angle_degrees"] - reference_angle)
    record = {"fps": FPS, "original_frame": PEAK, "finger_box_xyxy": FINGERS,
              "cuff_left_edge_rows": list(cuff_rows), "cuff_left_edge": profile,
              "lower_cuff_seam": seam,
              "cuff_box_xyxy": CUFF, "shoulder_box_xyxy": SHOULDER,
              "frame_51_regions": before_after, "return_frames": frames}
    frame_sheets(art, a, b, out, seam)
    (out / "wave-04-cuff-tilt-verification.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    main(p.parse_args().work)
