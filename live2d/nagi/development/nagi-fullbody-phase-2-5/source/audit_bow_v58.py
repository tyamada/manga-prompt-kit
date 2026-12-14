"""Review v58's full bow and mark differences against the approved drawings."""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

from compare_bow_art import (
    ART, BG, DEV, FPS, FULL, KEYS, LABELS, TRACKING, annotated_body, body_image,
    box_crop, draw_label, exterior, model_mask, pair_measures, playback, sheet,
    silhouette_peak, stripe, previous,
)

sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v53/source"))
from verify_bow_join import metrics, motion_rows

LEFT = (225, 221, 270, 300)
RIGHT = (374, 221, 434, 300)
LEFT_HAIR = (212, 325, 250, 420)
RIGHT_HAIR = (394, 340, 425, 415)
HEM = (228, 507, 416, 585)


def crop_table(path, title, items, columns):
    width, height = 1340, 272
    page = Image.new("RGB", (width, height * len(items) + 93), BG)
    draw = ImageDraw.Draw(page)
    draw_label(draw, (13, 8), title, 24)
    for row, (caption, box, panels) in enumerate(items):
        y = 48 + row * height
        draw_label(draw, (14, y), caption, 19)
        for j, (label, image) in enumerate(zip(columns[row], panels, strict=True)):
            x = 17 + j * 440
            draw_label(draw, (x, y + 34), label)
            page.paste(box_crop(image, box, 197), (x, y + 58))
    draw_label(draw, (14, page.height - 25), "瀬尾凪 / こまいろ日和 / CC BY 4.0", 14)
    page.save(path, quality=94, subsampling=0)


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    runtime = DEV / f"{TRACKING}58" / "runtime"
    rows = motion_rows(runtime, "bow")
    frames = previous.preview_runtime.render(runtime, rows, args.scratch, args.classes,
                                             args.cubism, "phase25-bow-v58-audit")
    pictures = [Image.fromarray(frame) for frame in frames]
    masks = [exterior(model_mask(frame)) for frame in frames]
    refs = [body_image(name) for name in ART]
    tiles, scores = [], []
    for i, label, (art, alpha) in zip(KEYS, LABELS, refs, strict=True):
        reference = exterior(alpha)
        overlay = annotated_body(art, pictures[i], reference, masks[i])
        tiles.append((f"{i/FPS:.3f}秒　{label}", (art, pictures[i], overlay)))
        scores.append({
            "reference": label, "frame": i, "seconds": round(i / FPS, 3),
            "full_outline": pair_measures(reference, masks[i]),
            "screen_left_shoulder": pair_measures(reference, masks[i], LEFT),
            "screen_right_shoulder": pair_measures(reference, masks[i], RIGHT),
            "screen_left_hair": pair_measures(reference, masks[i], LEFT_HAIR),
            "screen_right_hair": pair_measures(reference, masks[i], RIGHT_HAIR),
            "hem": pair_measures(reference, masks[i], HEM),
            "outer_edge_maxima": silhouette_peak(reference, masks[i]),
        })
    sheet(tiles, FULL, 387, 2, "「お礼」v58　待機・お礼01〜04",
          args.output / "key-poses.jpg", "原画 / v58 / 重ね合わせ　青緑＝原画側　朱＝v58側")

    poses = (
        (0, "0秒・2.333秒以降　画面左の袖とスカートのすき間", (214, 369, 296, 451)),
        (1, "0.433秒　画面左の肩・上腕袖、顔まわりの髪", (208, 66, 344, 300)),
        (2, "0.800秒　画面左の肩・上腕袖", (212, 197, 302, 315)),
        (3, "1.233秒　両耳付近の肌色と閉じたまぶた", (251, 167, 392, 267)),
        (3, "1.233秒　画面左の袖脇の後ろ髪", (202, 286, 277, 432)),
        (4, "1.933秒　両肩と上腕袖", (202, 198, 442, 308)),
    )
    captions = [("原画", "v58", "輪郭の重ね合わせ") for _ in poses]
    crop_table(args.output / "pose-differences.jpg", "「お礼」v58　決め姿勢に残る差",
               [(name, box, tiles[j][1]) for j, name, box in poses], captions)

    transitions = (
        (56, 2, 3, "0.933秒　耳の上に出始める肌色", (251, 140, 392, 230)),
        (70, 2, 3, "1.167秒　閉じる途中のまぶたと耳の輪郭", (254, 171, 391, 264)),
        (100, 3, 4, "1.667秒　開き始めのまぶたと耳の輪郭", (251, 155, 392, 272)),
        (112, 3, 4, "1.867秒　耳の上に淡い肌色が残る", (251, 147, 392, 267)),
        (128, 4, 5, "2.133秒　胸元の髪先とブラウスの陰影が重なる", (223, 225, 429, 391)),
        (130, 4, 5, "2.167秒　待機への切り替え途中の前髪・胸元", (224, 207, 429, 386)),
    )
    crop_table(args.output / "transition-differences.jpg", "「お礼」v58　途中姿勢を前後の原画で確認",
               [(text, box, (refs[low][0], pictures[i], refs[high][0]))
                for i, low, high, text, box in transitions],
               [(LABELS[low], "v58", LABELS[high]) for _, low, high, _, _ in transitions])
    playback(args.output, pictures, [art for art, _ in refs], KEYS, 58)

    results = metrics(frames)
    coordinates = np.asarray(results["sole_xy"])
    report = {
        "version": 58, "base_commit": "a1f0657", "canvas": [640, 960],
        "sampling_fps": FPS, "samples": len(frames), "poses": scores,
        "sole_max_xy_drift_px": np.max(np.abs(coordinates - coordinates[0]), axis=0).tolist(),
        "idle_return_frame": results["idle_return_frame"],
        "maximum_bright_stripe_counts": {y: max(stripe(frame, y) for frame in frames) for y in (334, 605)},
        "transition_probes": [{"frame": i, "references": [LABELS[low], LABELS[high]], "crop": box}
                              for i, low, high, _, box in transitions],
    }
    (args.output / "measurements.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("poses", "transition_probes")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("classes", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("output", type=Path)
    main(parser.parse_args())
