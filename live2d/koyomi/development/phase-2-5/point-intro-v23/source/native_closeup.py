"""Extract consecutive captured frames around the point-raise transition."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import package_native


def closeup(source, metrics, output, window, crop):
    package_native.CROP = crop
    labels = ("v22", "v23")
    font = ImageFont.truetype(package_native.FONT, 20)
    columns = []
    for key, label in zip(("before", "after"), labels, strict=True):
        raw = source/key/"take-1/native.mp4"
        start = json.loads(metrics.read_text())["takes"][len(columns)][
            "recordingMetrics"]["windows"][1]["voiceOnTimelineSec"]
        times = package_native.timestamps(raw)
        select = times[(times >= start+window[0]) & (times <= start+window[1])]
        frames, actual = package_native.stills(raw, select)
        columns.append((label, frames, actual-start))
    width = max(len(frames) for _, frames, _ in columns)*164
    row_height=crop[3]+41
    proof = Image.new("RGB", (width, row_height*2), "#f9f1ec")
    draw = ImageDraw.Draw(proof)
    for row, (label, frames, times) in enumerate(columns):
        for col, (frame, time) in enumerate(zip(frames, times, strict=True)):
            x, y = col*164, row*row_height
            draw.text((x+2, y+5), f"{label} {time:.3f}s", font=font, fill="#452733")
            proof.paste(Image.fromarray(frame), (x+2, y+33))
    proof.save(output, quality=95)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "metrics", "output"):
        parser.add_argument(key, type=Path)
    args=parser.parse_args()
    closeup(args.source,args.metrics,args.output,(4.465,4.575),(260,143,142,144))
