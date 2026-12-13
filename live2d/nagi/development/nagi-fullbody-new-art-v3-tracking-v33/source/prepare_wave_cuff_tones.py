"""Match wave-04 cuff tones around the preserved lower seam."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V32_SOURCE = ROOT.with_name(ROOT.name.removesuffix("33") + "32") / "source"
sys.path.insert(0, str(V32_SOURCE))
from prepare_wave_cuff_tilt import (SCALE, SX, SY, ease, hand_coordinates,
                                    inputs, read_sprite, remap, rows_in)
from prepare_wave_finger_tips import ART, SIZE

WEIGHTS = {44: .09, 45: .34, 46: .71, 47: 1., 48: .73, 49: .38, 50: .10}
# Lower cuff seams measured in the fixed 1.70-second comparison frame.
MODEL_X = (212, 214, 216, 218, 220, 222, 224, 226, 228, 230, 232, 234)
MODEL_Y = (317, 318, 319, 320, 321, 321, 322, 322, 321, 320, 318, 317)
ART_X = (208, 210, 212, 214, 216, 218, 220, 222, 224, 226, 228, 230, 232)
ART_Y = (315, 318, 319, 320, 321, 322, 322, 322, 321, 321, 320, 318, 315)


def soft_color(image, sigma):
    rgba = image.copy()
    rgba[..., :3] *= rgba[..., 3:]
    softened = cv2.GaussianBlur(rgba, (0, 0), sigma)
    np.divide(softened[..., :3], softened[..., 3:], out=softened[..., :3],
              where=softened[..., 3:] > 0)
    return softened


def color_cuff(cel, art_tones, reference, strength):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cosine = np.dot(ref_direction, direction)
    sine = ref_direction[0] * direction[1] - ref_direction[1] * direction[0]
    x, y = SX - center[0], SY - center[1]
    ref_x = x * cosine + y * sine + ref_center[0]
    ref_y = -x * sine + y * cosine + ref_center[1]

    aligned_x = 220 + (ref_x - 223) * (20 / 18)
    seam_model = np.interp(ref_x, MODEL_X, MODEL_Y)
    seam_art = np.interp(aligned_x, ART_X, ART_Y)
    aligned_y = ref_y - seam_model + seam_art
    target = remap(art_tones, (aligned_x - 20) / SCALE, aligned_y / SCALE)
    current = soft_color(cel, 2.7)
    difference = ref_y - seam_model

    red, green, blue, alpha = cel.transpose(2, 0, 1)
    skin = ((red > .49) & (red - green > .04) & (red - blue > .062) & (alpha > .20))
    hand = cv2.dilate(skin.astype("uint8"), np.ones((9, 9), dtype="uint8"))
    weight = (strength * ease((ref_x - 209) / 5) * ease((237 - ref_x) / 5)
              * ease((ref_y - 306) / 4) * ease((327 - ref_y) / 4)
              * ease((alpha - .91) / .06) * (SX < 243) * (hand == 0))

    # Transfer the broad fabric tone above the seam, then strengthen the
    # existing dark ridge in place. No alpha or geometry changes.
    tone = np.clip(target[..., :3] - current[..., :3], -.052, .052)
    front = ease((1.6 - difference) / 3.2) * ease((target[..., 3] - .82) / .14)
    fine = cel[..., :3] - soft_color(cel, 1.8)[..., :3]
    dark = np.minimum(np.mean(fine, axis=2), 0)
    line = np.exp(-.5 * (difference / 1.6) ** 2)
    adjusted = cel.copy()
    delta = .73 * tone * front[..., None] + (1.12 * dark * line)[..., None]
    adjusted[..., :3] = np.clip(cel[..., :3] + delta * weight[..., None], 0, 1)
    assert np.array_equal(adjusted[hand != 0], cel[hand != 0])
    return adjusted


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v32", "tracking-v33")
                    .replace("追従 v32", "追従 v33"), encoding="utf8")
    rows = rows_in(base)
    peak = next(row for row in rows if row[0] == "WaveJoined19_047")
    reference = hand_coordinates(read_sprite(base, peak))
    with Image.open(ART) as drawing:
        art = np.asarray(drawing.crop((0, 0, *SIZE)).convert("RGBA"), dtype="float32") / 255
    art_tones = soft_color(art, 2.7)
    changed = set()
    for row in rows:
        name = row[0]
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(row[4])
        if pose not in WEIGHTS:
            continue
        original = read_sprite(base, row)
        adjusted = color_cuff(original, art_tones, reference, WEIGHTS[pose])
        assert np.array_equal(original[..., 3], adjusted[..., 3])
        assert np.array_equal(original[SX >= 243], adjusted[SX >= 243])
        sprite = Image.fromarray(np.rint(adjusted * 255).astype("uint8"), "RGBA")
        box = sprite.getbbox()
        sprite.crop(box).save(work / f"{name}.png", optimize=True)
        row[1:3] = map(str, box[:2])
        changed.add(pose)
    if changed != WEIGHTS.keys():
        raise ValueError(f"Missing exposures: {WEIGHTS.keys() - changed}")
    with (work / "sprites.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    main(args.base, args.work)
