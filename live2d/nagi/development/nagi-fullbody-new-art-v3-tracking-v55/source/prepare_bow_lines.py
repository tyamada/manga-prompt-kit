"""Replace blended bow strokes with one registered drawing in each transition."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import ease, inputs

# The matched key cels are the model's copies of drawings 02, 03 and 04.
# Choose one donor in each interval so the hair and garment strokes stay single.
EDITS = ((151, 156, 162, 162), (163, 168, 174, 174))
BOX = (219, 138, 432, 346)


def raster(work, row):
    name, x, y, *_ = row
    image = Image.new("RGBA", (640, 1024))
    with Image.open(work / f"{name}.png") as patch:
        image.paste(patch.convert("RGBA"), (x, y))
    return np.array(image)


def knot(image):
    rgb = image[246:343, 305:344, :3].astype(np.int16)
    teal = (rgb[:, :, 1] - rgb[:, :, 0] > 32) & (rgb[:, :, 2] - rgb[:, :, 0] > 30)
    y, x = np.where(teal)
    return np.array([np.median(x) + 305, np.percentile(y, 20) + 246])


def remap(image, x, y):
    rgba = image.astype(np.float32) / 255
    rgba[:, :, :3] *= rgba[:, :, 3:4]
    return cv2.remap(rgba, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT)


def transition(body, fringe, guide, guide_fringe, placement, guide_placement, strength):
    x0, y0, x1, y1 = BOX
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    eye_y = np.mean(placement[[1, 3]])
    guide_eye_y = np.mean(guide_placement[[1, 3]])
    eye_delta = eye_y - guide_eye_y
    eye_shift_x = np.mean(placement[[0, 2]] - guide_placement[[0, 2]])
    mouth_y = placement[9]
    bow_knot, guide_knot = knot(body), knot(guide)

    # Align the hair to the eye line, the neckline to the jaw and knot, and
    # the shoulder seam to the smaller movement at the outside of the torso.
    chin_to_knot = ease((y - (mouth_y + 10)) / max(bow_knot[1] - mouth_y - 10, 9))
    collar_dy = (1 - chin_to_knot) * (mouth_y - guide_placement[9]) + chin_to_knot * (bow_knot[1] - guide_knot[1])
    side_weight = ease((np.abs(x - 322) - 22) / 38)
    shell_dy = collar_dy * (1 - side_weight) + eye_delta * .28 * side_weight
    hair_dy = eye_delta * (.48 + .52 * ease((y - (eye_y - 49)) / 40))
    shoulder = (ease((np.abs(x - 322) - 34) / 14)
                * ease((y - (eye_y + 3)) / 16) * ease((326 - y) / 28))
    collar = (ease((x - 272) / 15) * ease((374 - x) / 15)
              * ease((y - (mouth_y + 20 - .018 * (x - 322)**2)) / 6) * ease((327 - y) / 23))
    bangs = (ease((x - 276) / 12) * ease((363 - x) / 14)
             * ease((y - (eye_y - 62)) / 18) * ease((eye_y + 14 - y) / 10))

    local = body[y0:y1, x0:x1]
    donor = remap(guide, x - eye_shift_x * (1 - side_weight), y - shell_dy)
    donor_hair = remap(guide, x - eye_shift_x, y - hair_dy)
    # Keep the existing alpha and leave a narrow boundary at the silhouette.
    rim = cv2.distanceTransform((body[:, :, 3] > 245).astype("uint8"), cv2.DIST_L2, 3)[y0:y1, x0:x1]
    protected = ease((rim - 1.75) / 4)
    rgb = local[:, :, :3].astype(np.float32) / 255
    for pixels, weight in ((donor, np.maximum(collar, shoulder)), (donor_hair, bangs)):
        weight = (weight * strength * protected * ease((pixels[:, :, 3] - .92) / .06))[:, :, None]
        unpremultiplied = pixels[:, :, :3] / np.maximum(pixels[:, :, 3:4], 1e-8)
        rgb += weight * (unpremultiplied - rgb)
    local[:, :, :3] = np.rint(np.clip(rgb, 0, 1) * 255).astype("uint8")

    # Carry the over-eye fringe with the same registration as the base hair.
    foreground = fringe[y0:y1, x0:x1]
    old = foreground.astype(np.float32) / 255
    old[:, :, :3] *= old[:, :, 3:4]
    new = remap(guide_fringe, x - eye_shift_x, y - hair_dy)
    mix = old + (new - old) * (bangs * strength)[:, :, None]
    mix[:, :, :3] /= np.maximum(mix[:, :, 3:4], 1e-8)
    foreground[:] = np.rint(np.clip(mix, 0, 1) * 255).astype("uint8")
    return body, fringe


def save(work, row, image, crop=False):
    if crop:
        box = Image.fromarray(image, "RGBA").getbbox()
        row[1:3] = box[:2]
    else:
        with Image.open(work / f"{row[0]}.png") as original:
            box = (row[1], row[2], row[1] + original.width, row[2] + original.height)
    Image.fromarray(image, "RGBA").crop(box).save(work / f"{row[0]}.png", optimize=True)


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in inputs(base):
        copyfile(base / name, work / name)
    with (base / "sprites.csv").open(newline="", encoding="ascii") as stream:
        rows = [[name, int(x), int(y), int(order), *map(int, ids)]
                for name, x, y, order, *ids in csv.reader(stream)]
    body = {row[4]: row for row in rows if row[0].startswith("BowJoined53_")}
    fringe = {row[4]: row for row in rows if row[3] == 190 and len(row) == 5}
    placements = np.loadtxt(base / "placements.csv", delimiter=",")
    for first, middle, last, donor in EDITS:
        guide, guide_fringe = raster(base, body[donor]), raster(base, fringe[donor])
        for pose in range(first + 1, last):
            strength = float(ease((pose - first) / (middle - first)) * ease((last - pose) / (last - middle)))
            body_img, fringe_img = transition(raster(base, body[pose]), raster(base, fringe[pose]),
                                              guide, guide_fringe, placements[pose], placements[donor], strength)
            save(work, body[pose], body_img)
            save(work, fringe[pose], fringe_img, crop=True)
    with (work / "sprites.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)
    java = work / "TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v54", "tracking-v55")
                    .replace("追従 v54", "追従 v55"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
