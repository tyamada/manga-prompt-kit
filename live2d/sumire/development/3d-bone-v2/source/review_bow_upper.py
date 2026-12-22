"""Compare the bow revision using two Cubism Core frame folders at 24 fps."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from review_bow_seam import OUT, ROOT, frame, original, registered, rgb

BASE = "b9dc48e1"
FPS = 24
FRAME_COUNT = 205
PEAK = 148
BG = "#f6f4f8"
INK = "#2f2835"
# Silhouette extrema and the visible shoulder turns marked on the 512 px canvas.
LANDMARKS = {
    "crown": ((514, 69), (257, 162), (254, 97)),
    "hair_outer_R": ((327, 272), (156, 249), (139, 210)),
    "hair_outer_L": ((697, 268), (354, 252), (370, 210)),
    "shoulder_R": ((330, 342), (175, 287), (155, 279)),
    "shoulder_L": ((697, 342), (341, 287), (359, 279)),
}


def count_difference(a, b, top=0):
    return int(np.count_nonzero(np.any(np.asarray(a)[top:] != np.asarray(b)[top:], axis=2)))


def audit(before, after):
    max_lower = max_shoes = 0
    for n in range(FRAME_COUNT):
        a, b = frame(before, n), frame(after, n)
        max_lower = max(max_lower, count_difference(a, b, 500))
        max_shoes = max(max_shoes, count_difference(a, b, 949))
    rest = frame(after, 0)
    start_previous = count_difference(frame(before, 0), rest)
    end = count_difference(rest, frame(after, FRAME_COUNT - 1))
    shift_return = count_difference(rest, frame(after, 115))
    with (OUT / "contacts-core.csv").open(encoding="utf-8") as f:
        core = next(csv.DictReader(f))
    result = dict(
        baseline=BASE, fps=FPS, frame_count=FRAME_COUNT,
        most_deeply_bowed_frame=PEAK, reviewed_eye_frames=[list(range(134, 139)), list(range(169, 174))],
        max_pixels_changed_y500_through_floor=max_lower, max_pixels_changed_shoe_region=max_shoes,
        before_after_idle_pixel_difference=start_previous,
        after_shift_return_pixel_difference=shift_return,
        after_bow_return_pixel_difference=end,
        core=dict(samples=int(core["samples"]), hz=int(core["sample_hz"]),
                  max_shoe_vertex_difference_px=float(core["max_shoe_vertex_difference_px"]),
                  min_max_head_opacity=float(core["min_max_head_opacity"]),
                  overlapping_head_samples=int(core["head_switch_overlap_samples"]),
                  overlapping_head_frames_24fps=int(core["head_switch_overlap_frames_24fps"])),
    )
    if any((max_lower, max_shoes, start_previous, shift_return, end)):
        raise ValueError(result)
    (OUT / "bow-upper-revision-results.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")


def landmarks():
    with (OUT / "bow-upper-revision-landmarks.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("landmark", "raw_x", "raw_y", "registered_x", "registered_y",
                         "before_x", "before_y", "after_x", "after_y"))
        for name, (raw, before, after) in LANDMARKS.items():
            writer.writerow((name, *raw, *(round(p, 2) for p in registered(*raw)), *before, *after))


def panel(cells, name, box=None, scale=1):
    w, h = ((box[2] - box[0], box[3] - box[1]) if box else (512, 1024))
    w, h = round(w * scale), round(h * scale)
    gap, title = 4, 25
    out = Image.new("RGB", (len(cells[0]) * (w + gap), len(cells) * (h + title + gap)), BG)
    ink = ImageDraw.Draw(out)
    for row, items in enumerate(cells):
        for col, (label, im) in enumerate(items):
            x, y = col * (w + gap), row * (h + title + gap)
            crop = im.crop(box) if box else im
            out.paste(crop.resize((w, h), Image.Resampling.LANCZOS), (x, y + title))
            ink.text((x + 6, y + 6), label, fill=INK)
    out.save(OUT / name, quality=94, subsampling=0)


def sheets(before, after):
    art = original()
    peak = [("BOW ART - shoe aligned", art),
            ("BEFORE 6.167 s", frame(before, PEAK)),
            ("AFTER 6.167 s", frame(after, PEAK))]
    panel([peak], "bow-upper-peak-full.jpg", scale=.75)
    panel([peak], "bow-upper-peak-detail.png", box=(107, 20, 410, 354))
    frames = (128, 136, 142, 148, 171, 181, 204)
    pose_art = rgb(ROOT / "art/front.png")
    panel([
        [("FRONT ART" if n == 204 else "BOW ART - guide", pose_art if n == 204 else art) for n in frames],
        [(f"BEFORE {n/FPS:.3f} s", frame(before, n)) for n in frames],
        [(f"AFTER {n/FPS:.3f} s", frame(after, n)) for n in frames],
    ], "bow-upper-full-sequence.jpg", scale=.38)
    for label, indices in (("entry", range(134, 139)), ("return", range(169, 174))):
        panel([[(f"{title} {n/FPS:.3f} s", frame(folder, n)) for n in indices]
               for title, folder in (("BEFORE", before), ("AFTER", after))],
              f"bow-upper-eye-{label}.png", box=(135, 73, 377, 322))


def video_frames(before, after, out):
    out.mkdir(parents=True, exist_ok=True)
    bow, front = original(), rgb(ROOT / "art/front.png")
    for n in range(FRAME_COUNT):
        plate = Image.new("RGB", (1152, 792), BG)
        pen = ImageDraw.Draw(plate)
        poses = (("BOW ART - shoe aligned", bow) if 125 <= n <= 192 else ("FRONT ART", front),
                 ("BEFORE", frame(before, n)), ("AFTER", frame(after, n)))
        for col, (label, im) in enumerate(poses):
            x = col * 384
            plate.paste(im.resize((384, 768), Image.Resampling.LANCZOS), (x, 24))
            pen.text((x + 8, 5), label, fill=INK)
        pen.text((1012, 5), f"FRAME {n:03}  {n/FPS:.3f} s", fill=INK)
        plate.save(out / f"frame-{n:04}.png")


if __name__ == "__main__":
    before, after = map(Path, sys.argv[1:3])
    audit(before, after)
    landmarks()
    sheets(before, after)
    if len(sys.argv) > 3:
        video_frames(before, after, Path(sys.argv[3]))
