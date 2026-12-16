"""Measure the returned elbow boundary and confirm the joint positions."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v132/joint-audit"))
from measure_joints import BG, INK, font, measure

CROP = (210, 314, 258, 365)
ROI = (220, 329, 244, 344)


def dark(image):
    l, t, r, b = ROI
    red, green, blue = image[t:b, l:r].astype(np.int16).transpose(2, 0, 1)
    return (red < 150) & (green < 145) & (blue - red > 6)


def compare(before, after, reference, out):
    sequences = [
        np.memmap(work / f"compare/continuity-v{version}.rgb", dtype=np.uint8, mode="r").reshape(-1, 960, 640, 3)
        for work, version in ((before, 138), (after, 139))
    ]
    original = np.array(Image.open(reference).convert("RGB"))
    l, t, r, b = CROP
    board = Image.new("RGB", (1482, 633), BG)
    draw = ImageDraw.Draw(board)
    draw.text((20, 10), "瀬尾凪「あいさつ」｜ひじ内側の袖地の境目", font=font(29), fill=INK)
    draw.text((20, 53), "上段 v138　下段 v139　原画は1.900秒のF072", font=font(18), fill=INK)
    for col, frame in enumerate(range(71, 77)):
        x = 22 + col * 208
        draw.text((x, 88), f"{(frame - 15) / 30:.3f}秒 F{frame:03}", font=font(18), fill=INK)
        for clip, top in zip(sequences, (120, 362), strict=True):
            image = Image.fromarray(clip[frame, t:b, l:r])
            board.paste(image.resize((192, 204), Image.Resampling.BICUBIC), (x, top))
    draw.text((1270, 88), "原画 F072", font=font(19), fill=INK)
    for top in (120, 362):
        image = Image.fromarray(original[t:b, l:r])
        board.paste(image.resize((192, 204), Image.Resampling.BICUBIC), (1270, top))
    draw.text((20, 608), "瀬尾凪 / こまいろ日和 / CC BY 4.0", font=font(15), fill=INK)
    board.save(out / "elbow-fabric-comparison.jpg", quality=96, subsampling=0)

    art_mask = dark(original)
    masks = [dark(sequence[72]) for sequence in sequences]
    metrics = {
        "reference_frame": 72,
        "reference_roi": list(ROI),
        "dark_mask_pixels": [int(mask.sum()) for mask in (art_mask, *masks)],
        "dark_mask_disagreement_px": [int(np.count_nonzero(mask ^ art_mask)) for mask in masks],
        "extra_dark_pixels": [int(np.count_nonzero(mask & ~art_mask)) for mask in masks],
        "landmarks": {},
        "changed_frame_bounds": {},
    }
    def seam_depth(im):
        red = im[334:342, :, 0].astype(np.float32)
        flanks = (red[:, 233:236].mean(axis=1) + red[:, 240:243].mean(axis=1)) / 2
        return round(float(np.maximum(flanks - red[:, 237:239].mean(axis=1), 0).mean()), 3)

    def f071_seam(im):
        red = im[333:341, :, 0].astype(np.float32)
        return round(float(np.maximum((red[:,239] + red[:,241]) / 2 - red[:,240], 0).mean()), 3)

    metrics["f071_fabric_seam_depth_8bit"] = [f071_seam(sequence[71]) for sequence in sequences]
    metrics["f072_fabric_seam_depth_8bit"] = [seam_depth(sequence[72]) for sequence in sequences]
    metrics["hair_mask_identical_in_edited_frames"] = all(
        np.array_equal(dark(sequences[0][f]), dark(sequences[1][f])) for f in range(71, 77)
    )
    for f in range(66, 73):
        old, new = [measure(s[f]) for s in sequences]
        metrics["landmarks"][str(f)] = {"old": old[:3], "new": new[:3],
                                         "same": bool(np.array_equal(np.asarray(old[:3]), np.asarray(new[:3])))}
    for f in range(70, 78):
        yy, xx = np.where(np.any(sequences[0][f] != sequences[1][f], axis=-1))
        if len(xx):
            metrics["changed_frame_bounds"][str(f)] = [int(v) for v in (xx.min(), yy.min(), xx.max(), yy.max())]
    (out / "elbow-fabric-verification.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "reference", "out"):
        p.add_argument(name, type=Path)
    compare(**vars(p.parse_args()))
