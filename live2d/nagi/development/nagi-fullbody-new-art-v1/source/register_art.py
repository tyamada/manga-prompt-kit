"""Build full-body art sources before producing any Live2D meshes."""
import json
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

SIZE = (640, 1024)
SOLE = 982
ROOT = Path(__file__).resolve().parents[1]
INPUT, ART, PREVIEW = (ROOT / name for name in ("input", "art", "preview"))


def cut_background(source, idle=False):
    rgba = np.array(source.convert("RGBA"))
    if idle:
        rgba[rgba[..., 3] < 12] = 0
    else:
        r, g, b = rgba[..., :3].astype(np.float32).transpose(2, 0, 1)
        difference = g - np.maximum(r, b)
        alpha = np.clip((25 - difference) / 18, 0, 1)
        rgba[..., 1] = np.minimum(g, np.maximum(r, b) + 7)
        rgba[..., 3] = np.rint(255 * alpha).astype(np.uint8)
        rgba[rgba[..., 3] == 0] = 0
    return Image.fromarray(rgba)


def feet(source):
    a = np.asarray(source.getchannel("A"))
    bottom = np.nonzero(np.any(a > 120, axis=1))[0][-1]
    section = np.count_nonzero(a[max(0, bottom - 42):bottom + 1] > 120, axis=0) > 9
    columns = np.flatnonzero(section)
    split = np.argmax(np.diff(columns)) + 1
    if min(split, len(columns) - split) < 5:
        raise ValueError("Could not distinguish two shoes")
    return [float(np.mean(group)) for group in np.split(columns, [split])]


def fit(source, scale, x, y):
    return source.transform(
        SIZE, Image.Transform.AFFINE, (1 / scale, 0, -x / scale, 0, 1 / scale, -y / scale),
        Image.Resampling.BICUBIC,
    )

def align_contacts(pose, targets):
    left, right = feet(pose)
    y, x = np.indices((SIZE[1], SIZE[0]), dtype=np.float32)
    # Translate each lower leg toward its planted shoe. Fade the adjustment
    # in below the skirt and leave the drawn hip and upper body displacement.
    leg = np.clip((x-309)/22, 0, 1)
    below = np.clip((y-660)/220, 0, 1)
    below *= below*(3-2*below)
    delta = (targets[0]-left)*(1-leg) + (targets[1]-right)*leg
    pixels = cv2.remap(np.asarray(pose),x-below*delta,y,cv2.INTER_LINEAR)
    return Image.fromarray(pixels)


def outline(source):
    a = source.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    return np.asarray(a).astype(np.int16) - np.asarray(a.filter(ImageFilter.MinFilter(3))).astype(np.int16)


def strip(images, path):
    cell = (155, 248)
    board = Image.new("RGB", (cell[0] * len(images), cell[1]), "#eff1f5")
    for i, source in enumerate(images):
        thumb = source.resize(cell, Image.Resampling.LANCZOS)
        board.paste(thumb, (i * cell[0], 0), thumb)
    board.save(path)


def main():
    ART.mkdir(exist_ok=True)
    PREVIEW.mkdir(exist_ok=True)
    records = {}
    config = json.loads((INPUT / "registration.json").read_text())
    idle = cut_background(Image.open(INPUT / "idle-original.png"), idle=True)
    left, right = feet(idle)
    floor = idle.getbbox()[3]
    scale = .616
    center = (left + right) / 2
    idle_offset = (320 - scale * center, SOLE - scale * floor)
    idle = fit(idle, scale, *idle_offset)
    idle.save(ART / "idle.png", optimize=True)
    target = feet(idle)
    base_ink = outline(idle)
    for group, spec in config.items():
        sheet = Image.open(INPUT / f"{group}-original.png")
        before, after, overlays = [idle], [idle], [idle]
        for n, (x0, x1) in enumerate(zip(spec["bounds"], spec["bounds"][1:])):
            name = f"{group}-{n + 1:02}"
            pose = cut_background(sheet.crop((x0, 0, x1, sheet.height)))
            bbox = pose.getbbox()
            top, floor = bbox[1], bbox[3]
            l, r = feet(pose)
            pivot = (l + r) / 2
            # Use the shared image scale for this family. Its bow height and
            # lateral weight transfer survive the feet-based registration.
            s = spec["scale"]
            y = SOLE - s * floor
            before.append(fit(pose, s, 320 - s * (bbox[0] + bbox[2]) / 2, y))
            offset = (320 - s * (pivot + x0), y)
            aligned = align_contacts(fit(pose, s, offset[0] + s * x0, y),target)
            aligned.save(ART / f"{name}.png", optimize=True)
            after.append(aligned)
            pose_ink = outline(aligned) > 0
            guide = np.zeros((SIZE[1], SIZE[0], 3), dtype=np.uint8) + 247
            guide[base_ink > 0] = (38, 111, 165)
            guide[pose_ink] = (194, 69, 125)
            guide[(base_ink > 0) & pose_ink] = (104, 51, 161)
            overlays.append(Image.fromarray(guide).convert("RGBA"))
            records[name] = {
                "scale": s, "offset": offset, "source_top_px": top, "source_sole_px": floor,
                "source_shoes_x_px": [round(l + x0, 1), round(r + x0, 1)],
                "aligned_shoes_x_px": [round(x, 1) for x in feet(aligned)],
            }
        strip(before, PREVIEW / f"{group}-before.png")
        strip(after, PREVIEW / f"{group}-after.png")
        strip(overlays, PREVIEW / f"{group}-outline.png")
    (ART / "registration-result.json").write_text(
        json.dumps({"canvas": SIZE, "sole_y_px": SOLE, "idle_shoes_x_px": target,
                    "idle": {"scale": scale, "offset": idle_offset}, "poses": records}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
