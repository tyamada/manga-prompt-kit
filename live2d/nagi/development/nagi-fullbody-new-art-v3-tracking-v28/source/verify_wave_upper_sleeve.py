"""Compare wave-04 and the 13 Core frames from 1.57 through 1.97 seconds."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "nagi-fullbody-phase-2-5" / "source"))
from compare_baseline import body_image, exterior, mask_edge, model_mask, pair_measures

FPS = 30
FRAMES = range(47, 60)
CROP = (43, 153, 313, 432)
SHOULDER = (237, 223, 268, 285)
FOLD = (205, 316, 235, 340)
BACKGROUND = "#f3f4f7"
INK = "#172333"
ART_COLOR = "#b82573"
MODEL_COLOR = "#007896"


def hand(frame):
    r, g, b = frame[157:395, 43:250].astype("int16").transpose(2, 0, 1)
    mask = (r > 143) & (r - g > 14) & (r - b > 20)
    y, x = np.where(mask)
    wrist = y >= y.max() - 5
    return (mask, (float(np.median(x) + 43), float(np.median(y) + 157)),
            (float(np.median(x[wrist]) + 43), int(y.max() + 157)))


def core_frames(raw):
    return np.memmap(raw, mode="r", dtype="uint8").reshape(-1, 960, 640, 3)


def crop(frame, box=CROP):
    return Image.fromarray(frame).crop(box)


def outline(frame):
    return mask_edge(exterior(model_mask(frame)))


def overlay(reference, frame, reference_edge):
    x0, y0, x1, y1 = CROP
    muted = np.uint8(np.round(128 + .5 * frame.astype("float32")).clip(0, 255))
    img = crop(muted)
    draw = ImageDraw.Draw(img)
    for contour, color in ((reference_edge, ART_COLOR), (outline(frame), MODEL_COLOR)):
        y, x = np.where(contour[y0:y1, x0:x1])
        draw.point(list(zip(x.tolist(), y.tolist())), fill=color)
    return img


def draw_sheets(art, a, b, out):
    font = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 18)
    small = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 15)
    art_edge = outline(art)
    wide = Image.new("RGB", (1452, 1035), BACKGROUND)
    d = ImageDraw.Draw(wide)
    d.text((15, 9), "あいさつの戻り 1.57〜1.97秒｜原画04とv28の輪郭", font=font, fill=INK)
    d.text((15, 35), "原画04は1.70秒の照合姿勢。他のコマは戻りの軌道を同じ画角で表示。", font=small, fill=INK)
    d.text((900, 35), "紫：原画04", font=small, fill=ART_COLOR)
    d.text((1040, 35), "青：v28", font=small, fill=MODEL_COLOR)
    for idx, i in enumerate(FRAMES):
        x, y = 12 + idx % 5 * 286, 65 + idx // 5 * 315
        d.text((x + 4, y), f"{i/FPS:.2f}秒", font=font, fill=INK)
        wide.paste(overlay(art, b[i], art_edge), (x, y + 28))
    d.text((16, 1004), "瀬尾凪 / こまいろ日和・CC BY 4.0　Cubism Core・30 fps", font=small, fill=INK)
    wide.save(out / "wave-04-overlays-157-197.jpg", quality=95)

    detail = Image.new("RGB", (1146, 714), BACKGROUND)
    d = ImageDraw.Draw(detail)
    d.text((15, 9), "あいさつの戻り｜肩と上腕・袖口下のしわ", font=font, fill=INK)
    for row, i in enumerate((51, 53)):
        y = 44 + row * 322
        panels = (("原画04", crop(art)), ("v27", crop(a[i])),
                  ("v28", crop(b[i])), ("原画04 / v28", overlay(art, b[i], art_edge)))
        for col, (label, img) in enumerate(panels):
            x = 12 + col * 284
            d.text((x + 4, y), f"{i/FPS:.2f}秒　{label}", font=font, fill=INK)
            detail.paste(img, (x, y + 28))
    d.text((15, 688), "瀬尾凪 / こまいろ日和・CC BY 4.0", font=small, fill=INK)
    detail.save(out / "wave-upper-sleeve-detail.jpg", quality=95)


def count_fold_edges(frame):
    x0, y0, x1, y1 = FOLD
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 40, 80)
    return int(np.count_nonzero(edges[y0:y1, x0:x1]))


def main(work):
    out = ROOT / "preview"
    art = np.asarray(body_image("wave-04")[0])
    a, b = (core_frames(work / f"wave-entry-{v}.rgb") for v in ("v27", "v28"))
    centers = []
    for i in FRAMES:
        m0, c0, w0 = hand(a[i])
        m1, c1, w1 = hand(b[i])
        centers.append({"frame": i, "v27_hand_xy": c0, "v28_hand_xy": c1,
                        "v27_wrist_xy": w0, "v28_wrist_xy": w1,
                        "hand_mask_iou_pct": round(100 * (m0 & m1).sum() / (m0 | m1).sum(), 2)})
    assert all(max(abs(x - y) for x, y in zip(row["v27_hand_xy"], row["v28_hand_xy"])) <= 1
               and max(abs(x - y) for x, y in zip(row["v27_wrist_xy"], row["v28_wrist_xy"])) <= 1
               for row in centers)
    masks = [exterior(model_mask(f)) for f in (art, a[51], b[51])]
    shoulder = {version: pair_measures(masks[0], mask, SHOULDER)
                for version, mask in zip(("v27", "v28"), masks[1:], strict=True)}
    record = {"fps": FPS, "hand_and_wrist_px": centers, "shoulder_roi_xyxy": SHOULDER,
              "frame_51_shoulder": shoulder, "fold_roi_xyxy": FOLD,
              "frame_53_fold_edge_pixels": {"v27": count_fold_edges(a[53]),
                                            "v28": count_fold_edges(b[53])}}
    assert shoulder["v28"]["edge_mean_px"] < shoulder["v27"]["edge_mean_px"]
    draw_sheets(art, a, b, out)
    (out / "wave-upper-sleeve-verification.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    main(parser.parse_args().work)
