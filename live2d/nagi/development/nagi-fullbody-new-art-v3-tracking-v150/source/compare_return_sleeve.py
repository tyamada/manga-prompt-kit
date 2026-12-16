"""Compare the sleeve as the arm returns to idle."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def compare(before, after, reference, next_reference, output):
    frames = [
        np.memmap(path / f"compare/continuity-v{version}.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
        for path, version in ((before, 149), (after, 150))
    ]
    art = np.array(Image.open(reference).convert("RGB"))
    next_art = np.array(Image.open(next_reference).convert("RGB"))
    crop = (240, 315, 276, 352)
    panel = Image.new("RGB", (1208, 471), "#f3f5f8")
    pen = ImageDraw.Draw(panel)
    title = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 24)
    label = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 15)
    pen.text((14, 12), "瀬尾凪「あいさつ」　待機へ戻るときの袖地", font=title, fill="#142238")
    pen.text((14, 49), "上段 v149　下段 v150　右2列は2.300秒と2.500秒の原画", font=label, fill="#142238")
    for i, frame in enumerate([85, 86, 87, 88, 90, None, None]):
        x = 14 + 170 * i
        caption = ("原画 F084" if i == 5 else "原画 F090") if frame is None else f"{(frame-15)/30:.3f}秒 F{frame:03d}"
        pen.text((x, 81), caption, font=label, fill="#142238")
        for j, seq in enumerate(frames):
            crop_im = Image.fromarray((art if i == 5 else next_art) if frame is None else seq[frame]).crop(crop)
            panel.paste(crop_im.resize((158, 163), Image.Resampling.BICUBIC), (x, 105 + 175 * j))
    pen.text((14, 449), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=label, fill="#142238")
    panel.save(output / "return-sleeve-comparison.jpg", quality=96, subsampling=0)

    def seam(image):
        core = image[333:340, 251:253, 0].astype(np.float32)
        sides = image[333:340, [249, 254], 0].astype(np.float32)
        return round(float(np.maximum(sides.mean(axis=1) - core.mean(axis=1), 0).mean()), 3)

    bounds = {}
    for f in range(85, 93):
        y, x = np.where(np.any(frames[0][f] != frames[1][f], axis=2))
        if len(x):
            bounds[f] = [int(x.min()), int(y.min()), int(x.max()), int(y.max())]
    result = {
        "dot_red_f086_f087": [[int(seq[86, 342, 249, 0]), int(seq[87, 342, 250, 0])] for seq in frames],
        "f087_seam_depth_8bit": [seam(image) for image in (frames[0][87], frames[1][87])],
        "shade_depth_8bit_f085_to_f090": [[seam(seq[f]) for f in range(85, 91)] for seq in frames],
        "f090_identical": bool(np.array_equal(frames[0][90], frames[1][90])),
        "changed_frame_bounds": bounds,
        "f071_f072_identical": bool(np.array_equal(frames[0][71:73], frames[1][71:73])),
    }
    (output / "return-sleeve-verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("before", "after", "reference", "next_reference", "output"):
        parser.add_argument(arg, type=Path)
    compare(**vars(parser.parse_args()))
