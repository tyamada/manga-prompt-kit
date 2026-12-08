"""Cut transparent full-body cels and register their feet in the model canvas."""
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

REFERENCE = Path(__file__).resolve().parents[2] / "pose-reference-v1"
GROUND = 3450
COLUMNS = (0, 520, 990, 1536)
# Measured shoe centers (reference-sheet pixels), from viewer left to right.
SHOES = {
    "Pose": (
        (259.3, 321.7), (732.9, 794.3), (1206.3, 1268.2),
        (270.3, 326.1), (741.6, 792.2), (1205, 1263.1),
        (261.8, 323.2), (738.3, 794.2), (1210.4, 1269.2),
    ),
    "Expression": (
        (268, 330.6), (734.5, 797.1), (1201, 1264),
        (267.4, 330.5), (734.4, 797.5), (1200.9, 1264.1),
    ),
}


def cut(image, box):
    rgb = np.asarray(image.crop(box))
    light = (rgb.min(axis=2) > 218) & (np.ptp(rgb, axis=2) < 38)
    _, labels = cv2.connectedComponents(light.astype(np.uint8), connectivity=4)
    foreground = labels != labels[0, 0]
    pale = (rgb.min(axis=2) > 241) & (np.ptp(rgb, axis=2) < 14)
    _, holes, stats, _ = cv2.connectedComponentsWithStats(pale.astype(np.uint8))
    for label in range(1, len(stats)):
        if 3 <= stats[label, cv2.CC_STAT_AREA] <= 100:
            foreground[holes == label] = False
    y, x = np.where(foreground)
    left, top, right, bottom = x.min() - 1, y.min() - 1, x.max() + 2, y.max() + 2
    rgba = np.dstack((rgb, foreground.astype(np.uint8) * 255))
    rgba[~foreground] = 0
    return Image.fromarray(rgba[top:bottom, left:right]), left + box[0], bottom - 2


def interpolate_idle(registered, output, manifest):
    """Add in-betweens from the registered idle drawings."""
    scale = 3380 / 327
    shape = (340, 160)
    grid_y, grid_x = np.mgrid[:shape[0], :shape[1]].astype(np.float32)
    plates = []
    for art, x, y in registered:
        data = np.asarray(art, dtype=np.float32) / 255
        data[:, :, :3] *= data[:, :, 3:4]
        matrix = np.float32([[1, 0, x / scale], [0, 1, y / scale]])
        plates.append(cv2.warpAffine(data, matrix, shape[::-1]))
    greys = [
        cv2.cvtColor(np.uint8(np.clip(cel[:, :, :3] + 1 - cel[:, :, 3:4], 0, 1) * 255),
                     cv2.COLOR_RGB2GRAY)
        for cel in plates
    ]
    engine = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for pair in range(2):
        first, second = plates[pair:pair + 2]
        forward = engine.calc(greys[pair], greys[pair + 1], None)
        backward = engine.calc(greys[pair + 1], greys[pair], None)
        # Both source images already share the same shoe anchors.
        forward[-25:] *= np.linspace(1, 0, 25)[:, None, None]
        backward[-25:] *= np.linspace(1, 0, 25)[:, None, None]
        for step, fraction in enumerate((.25, .50, .75)):
            a = cv2.remap(first, grid_x - fraction * forward[:, :, 0],
                          grid_y - fraction * forward[:, :, 1], cv2.INTER_LINEAR)
            b = cv2.remap(second, grid_x - (1 - fraction) * backward[:, :, 0],
                          grid_y - (1 - fraction) * backward[:, :, 1], cv2.INTER_LINEAR)
            cel = a * (1 - fraction) + b * fraction
            alpha = cel[:, :, 3:4]
            cel[:, :, :3] = np.divide(cel[:, :, :3], alpha, out=np.zeros_like(cel[:, :, :3]),
                                      where=alpha > .008)
            art = Image.fromarray(np.uint8(np.clip(cel, 0, 1) * 255))
            left, top, right, bottom = art.getbbox()
            index = 10 + pair * 3 + step
            name = f"KurumiPose{index}"
            art.crop((left, top, right, bottom)).save(output / f"{name}.png")
            manifest.append(f"Pose\t{index}\t{name}\t{left * scale:.3f}\t{top * scale:.3f}\t{scale:.6f}")


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    manifest = []
    registered_idle = []
    sheets = (
        ("Pose", "motion-poses.png", (0, 340, 682, 1024), 327),
        ("Expression", "expressions.png", (0, 508, 1024), 480),
    )
    for group, filename, rows, nominal_height in sheets:
        with Image.open(REFERENCE / filename) as source:
            source = source.convert("RGB")
        scale = 3380 / nominal_height
        for row, (top, bottom) in enumerate(zip(rows, rows[1:])):
            for column, (left, right) in enumerate(zip(COLUMNS, COLUMNS[1:])):
                index = row * 3 + column
                name = f"Kurumi{group}{index + 1}"
                art, origin_x, sole = cut(source, (left, top, right, bottom))
                shoe_left, shoe_right = SHOES[group][index]
                if group == "Pose" and row == 1:
                    # Match the neutral drawing's shoe spacing, while keeping
                    # upper-body offsets authored relative to the two shoes.
                    neutral_left, neutral_right = SHOES[group][4]
                    width_factor = (neutral_right - neutral_left) / (shoe_right - shoe_left)
                    art = art.resize((round(art.width * width_factor), art.height),
                                     Image.Resampling.LANCZOS)
                else:
                    width_factor = 1
                x = 793 + (origin_x - (shoe_left + shoe_right) / 2) * scale * width_factor
                y = GROUND - (art.height - 2) * scale
                assert 0 < x < 1664 and 0 < y < GROUND and sole < bottom
                if group == "Pose" and row == 1:
                    registered_idle.append((art, x, y))
                art.save(output / f"{name}.png")
                manifest.append(f"{group}\t{index + 1}\t{name}\t{x:.3f}\t{y:.3f}\t{scale:.6f}")
    interpolate_idle(registered_idle, output, manifest)
    (output / "cels.tsv").write_text("\n".join(manifest) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
