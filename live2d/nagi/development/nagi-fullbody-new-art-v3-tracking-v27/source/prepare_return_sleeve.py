"""Align the return cuff and hair with approved full-body drawing wave-04."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEVELOPMENT = ROOT.parent
sys.path.insert(0, str(DEVELOPMENT / "nagi-fullbody-new-art-v3-tracking-v18" / "source"))
from package_production import inputs

ART = DEVELOPMENT / "nagi-fullbody-new-art-v3" / "art" / "wave-04.png"
SIZE = (640, 646)
SCALE = .9375
X, Y = np.meshgrid(*(np.arange(n, dtype="float32") for n in SIZE))
SX, SY = X * SCALE + 20, Y * SCALE
WEIGHTS = {44: .10, 45: .26, 46: .62, 47: 1., 48: .68, 49: .42, 50: .20, 51: .08}


def ease(values):
    t = np.clip(values, 0, 1)
    return t * t * (3 - 2 * t)


def distance_field(alpha):
    covered = (alpha > .45).astype("uint8")
    return (cv2.distanceTransform(covered, cv2.DIST_L2, 5)
            - cv2.distanceTransform(1 - covered, cv2.DIST_L2, 5))


def wrist(cel):
    r, g, b, alpha = cel.transpose(2, 0, 1)
    skin = (r > .55) & (r-g > .06) & (r-b > .08) & (alpha > .8)
    y, x = np.where(skin & (SX < 250) & (SY >= 158) & (SY < 345))
    bottom = max(y)
    return np.median(x[y >= bottom-5]), bottom


def align_donor(donor, point, reference):
    dx, dy = np.subtract(point, reference)
    toward_elbow = ease((376 - SY) / 72)
    # Follow the hand at the cuff and taper the shift into the elbow.
    dx = (dx * toward_elbow + 1.5 * (1 - toward_elbow)).astype("float32")
    dy = (dy * toward_elbow - 1.5 * (1 - toward_elbow)).astype("float32")
    premul = donor.copy()
    premul[..., :3] *= premul[..., 3:]
    remapped = cv2.remap(premul, X - dx, Y - dy, cv2.INTER_LINEAR)
    np.divide(remapped[..., :3], remapped[..., 3:], out=remapped[..., :3],
              where=remapped[..., 3:] > 0)
    return remapped


def correct(cel, donor, weight):
    original = np.asarray(cel, dtype="float32") / 255
    point = wrist(original)
    reference = wrist(donor)
    art = align_donor(donor, point, reference)
    wrist_y = point[1] * SCALE
    # Start below the existing hand and fade before the chest and skirt.
    sleeve = (ease((SY - wrist_y - 1) / 19)
              * ease((395 - SY) / 24) * ease((269 - SX) / 26))
    hair = (ease((SY - 360) / 19) * ease((454 - SY) / 27)
            * ease((247 - SX) / 22))
    amount = weight * np.maximum(sleeve, hair)
    src_alpha, art_alpha = original[..., 3], art[..., 3]
    field = ((1 - amount) * distance_field(src_alpha)
             + amount * distance_field(art_alpha))
    coverage = np.clip(field + .5, 0, 1)
    mix = ease((amount - .18) / .72) * art_alpha
    mix = np.where(src_alpha < .45, art_alpha, mix)
    output = original.copy()
    output[..., :3] += (art[..., :3] - original[..., :3]) * mix[..., None]
    opaque_alpha = np.maximum(src_alpha, art_alpha)
    output[..., 3] = coverage * opaque_alpha
    # Keep original coverage where the drawings agree, including their antialiasing.
    same_side = (src_alpha > .45) == (art_alpha > .45)
    output[..., 3] = np.where(same_side, src_alpha + (art_alpha - src_alpha) * amount,
                               output[..., 3])
    output[..., 3] = np.where((amount > .03) & (src_alpha < .45) & (field < -.5),
                               0, output[..., 3])
    output = np.where(amount[..., None] > .03, output, original)
    return Image.fromarray(np.rint(np.clip(output, 0, 1) * 255).astype("uint8"), "RGBA")


def main(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf8").replace("tracking-v26", "tracking-v27")
                    .replace("追従 v26", "追従 v27"), encoding="utf8")
    with Image.open(ART) as drawing:
        donor = np.asarray(drawing.crop((0, 0, *SIZE)).convert("RGBA"), dtype="float32") / 255
    layout = work / "sprites.csv"
    with layout.open(newline="", encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    changed = []
    for row in rows:
        name, x, y, _, *poses = row
        if not name.startswith("WaveJoined19_"):
            continue
        pose = int(poses[0])
        if pose not in WEIGHTS:
            continue
        canvas = Image.new("RGBA", SIZE)
        with Image.open(base / f"{name}.png") as sprite:
            canvas.paste(sprite.convert("RGBA"), (int(x), int(y)))
        corrected = correct(canvas, donor, WEIGHTS[pose])
        box = corrected.getbbox()
        corrected.crop(box).save(work / f"{name}.png", optimize=True)
        row[1:3] = map(str, box[:2])
        changed.append(pose)
    if changed != list(WEIGHTS):
        raise ValueError(f"Unexpected return poses: {changed}")
    with layout.open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    main(args.base, args.work)
