"""Register two new bow paintings on the same canvas as the approved bow."""
from pathlib import Path

from PIL import Image, ImageDraw

from review_bow_seam import original

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art"
SCALE = 70 / 104.5
FLOOR = 990
# Measured centres of the visible sole edges, left to right in the image.
SOLE_POINTS = {
    "entry": ((460.0, 1487), (562.5, 1487)),
    "rise": ((459.5, 1488), (562.5, 1488)),
}


def registered(pose):
    left, right = SOLE_POINTS[pose]
    cx = (left[0] + right[0]) / 2
    ground = max(left[1], right[1])
    drawing = Image.open(ART / f"bow-{pose}-raw.png").convert("RGB")
    return drawing.transform((512, 1024), Image.Transform.AFFINE,
        (1 / SCALE, 0, cx - 256 / SCALE, 0, 1 / SCALE, ground - FLOOR / SCALE),
        Image.Resampling.BICUBIC)


def main():
    entry = registered("entry")
    rise = registered("rise")
    entry.save(ART / "bow-entry.png")
    rise.save(ART / "bow-rise.png")
    neutral = Image.open(ART / "front.png").convert("RGB")
    poses = [("NEUTRAL", neutral), ("BOW ENTRY", entry),
             ("DEEPEST BOW", original()), ("BOW RETURN", rise)]
    w, h, top = 256, 512, 22
    sheet = Image.new("RGB", (w * len(poses), top + h), "#f6f4f8")
    ink = ImageDraw.Draw(sheet)
    for i, (label, drawing) in enumerate(poses):
        x = i * w
        sheet.paste(drawing.resize((w, h), Image.Resampling.LANCZOS), (x, top))
        ink.text((x + 9, 5), label, fill="#2f2835")
    y = top + FLOOR // 2
    for x in range(0, sheet.width, 14):
        ink.line((x, y, x + 6, y), fill="#6d6689")
    sheet.save(ROOT / "verification/bow-intermediate-art.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    main()
