"""Register the 14 new drawings and transfer local motion-cel corrections."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
OLD = ROOT.with_name(ROOT.name.removesuffix("86") + "85")
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v82/source"))
from smooth_brow_fringe import ease, inputs
sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import previous, read

BG = np.array((244, 245, 248), dtype=np.float32)
SCALE = .9375
WIDTH, HEIGHT = 640, 960
HOLD = 12
FPS = 30
# Regions in the fixed Core render, ordered by the authored keys.
REGIONS = {
    ("wave", 36): [(80, 190, 262, 439)],
    ("wave", 53): [(134, 181, 263, 380)],
    ("explain", 23): [(148, 201, 270, 438)],
    ("explain", 36): [(135, 207, 267, 423)],
    ("bow", 9): [(200, 208, 441, 474)],
    ("bow", 50): [(205, 260, 448, 533)],
    ("bow", 65): [(204, 233, 440, 489)],
    ("shift", 17): [(163, 293, 258, 539), (383, 331, 469, 539), (237, 438, 400, 563)],
    ("shift", 37): [(158, 295, 255, 539), (380, 325, 464, 539), (232, 438, 414, 563)],
    ("shift", 74): [(183, 298, 271, 537), (398, 329, 477, 537), (250, 438, 434, 563)],
}


def foreground(rgb):
    # All illustrations were authored against a neutral light background.
    signed = rgb.astype(np.int16)
    return ((signed.max(axis=2) < 186) |
            ((signed.max(axis=2)-signed.min(axis=2) > 20) & (signed.min(axis=2) < 221)))


def anchors(image):
    mask = foreground(image)
    rows = np.flatnonzero(mask.sum(axis=1) > max(6, image.shape[1]*.017))
    top, bottom = int(rows[0]), int(rows[-1])
    foot = np.where(mask[max(top, bottom-round((bottom-top)*.06)):bottom+1])[1]
    return float((foot.min()+foot.max())/2), top, bottom


def register_body(art, before):
    ax, ay, ab = anchors(art)
    bx, by, bb = anchors(before)
    scale = (bb-by)/(ab-ay)
    matrix = np.float32([[scale, 0, bx-scale*ax], [0, scale, bb-scale*ab]])
    return cv2.warpAffine(art, matrix, (WIDTH, HEIGHT), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(map(float, BG)))


def registered_head(art, before):
    # Align the hair crown and the ribbon, so cheek/nose differences remain visible.
    def points(img):
        rgb = img.astype(np.int16)
        dark = img.max(axis=2) < 128
        rows = np.flatnonzero(dark.sum(axis=1) >= max(6, img.shape[1]*.018))
        b, a = rows[0], rows[len(rows)//10]
        crown_x = np.median(np.where(dark[b:a+1])[1])
        teal = (rgb[...,1]-rgb[...,0] > 21) & (rgb[...,2]-rgb[...,0] > 23)
        h, w = img.shape[:2]
        teal[:, :int(w*.27)] = False
        teal[:, int(w*.73):] = False
        teal[:int(h*.59)] = False
        ty, tx = np.where(teal)
        return np.array([crown_x, b], dtype=np.float32), np.array([np.median(tx), np.median(ty)], dtype=np.float32)

    x0, y0, x1, y1 = (205, 45, 443, 334)
    base = before[y0:y1, x0:x1]
    ac, ar = points(art)
    bc, br = points(base)
    scale = (br[1]-bc[1])/(ar[1]-ac[1])
    origin = br+np.array((x0, y0))-scale*ar
    matrix = np.float32([[scale, 0, origin[0]], [0, scale, origin[1]]])
    return cv2.warpAffine(art, matrix, (WIDTH, HEIGHT), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(map(float, BG)))


def region_mask(rectangles):
    y, x = np.mgrid[:HEIGHT, :WIDTH].astype(np.float32)
    mask = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
    for l, t, r, b in rectangles:
        mask = np.maximum(mask, ease((x-l)/16)*ease((r-x)/16)*ease((y-t)/14)*ease((b-y)/14))
    return mask


def correction(before, target, mask):
    grey = lambda rgb: cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    flow = cv2.calcOpticalFlowFarneback(grey(target), grey(before), None, .5, 3, 21, 4, 5, 1.2, 0)
    flow = cv2.GaussianBlur(flow, (0, 0), 3.1)
    flow *= np.minimum(1., 2.8/np.maximum(np.linalg.norm(flow, axis=2), 1e-4))[..., None]
    y, x = np.mgrid[:HEIGHT, :WIDTH].astype(np.float32)
    moved = cv2.remap(before, x+flow[...,0], y+flow[...,1], cv2.INTER_LINEAR)
    delta = target.astype(np.float32)-moved
    # Transfer small shading differences chiefly where both drawings show the same material.
    support = foreground(moved) & foreground(target)
    support = cv2.GaussianBlur(cv2.erode(support.astype(np.float32), np.ones((5,5), np.uint8)), (0,0), 1)
    shade = np.clip(delta, -42, 42) * support[...,None] * .22
    return flow*mask[...,None], shade*mask[...,None]


def adjust_sprite(path, x, y, flow, shade, weight, split_shift):
    with Image.open(path) as stream:
        rgba = np.asarray(stream.convert("RGBA")).astype(np.float32)/255
    hh, ww = rgba.shape[:2]
    yy, xx = np.mgrid[:hh, :ww].astype(np.float32)
    u, v = (xx+x)*SCALE+20, (yy+y)*SCALE
    offsets = cv2.remap(flow, u, v, cv2.INTER_LINEAR)
    colors = cv2.remap(shade, u, v, cv2.INTER_LINEAR)
    # Keep feet, the waist join on split cels, and source texture boundaries registered.
    guard = ease(xx/4)*ease((ww-1-xx)/4)*ease(yy/4)*ease((hh-1-yy)/4)
    if split_shift:
        guard *= ease(abs(v-357*SCALE)/14)
    offsets *= (weight*guard/SCALE)[...,None]
    alpha = rgba[..., 3:4]
    rgba[..., :3] *= alpha
    mapped = cv2.remap(rgba, xx+offsets[...,0], yy+offsets[...,1], cv2.INTER_LINEAR)
    a = mapped[...,3:4]
    rgb = mapped[...,:3]/np.maximum(a, 1e-6)
    rgb += colors*(weight/255*guard[...,None])*ease((a-.75)/.24)
    png = np.rint(np.clip(np.concatenate((rgb,a), axis=2),0,1)*255).astype(np.uint8)
    Image.fromarray(png).save(path, optimize=True)


def baseline_data():
    records = read(OLD/"motion-art/frames.json")["frames"]
    durations = read(OLD/"preview/motions/verification.json")["motions"]
    groups = {}
    start = 1
    for item in durations:
        key = item["file"].removeprefix("nagi-v85-").removesuffix(".mp4")
        groups[key] = (start+HOLD, item["video_frames"]-2*HOLD)
        start += item["video_frames"]
    return records, groups


def prepare(base, work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    plates = [row[0] for row in csv.reader((base/"turn-plates.csv").open())]
    full_inputs = [*inputs(base), "ThinkBrow.png", "bow-ear-offsets.csv", "bow-lid-ink.csv",
                   *(f"{prefix}{index}.png" for prefix in ("ThinkSkin","ThinkBrowExtension") for index in plates)]
    for name in full_inputs:
        copyfile(base/name, work/name)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v85", "tracking-v86")
                    .replace("追従 v85", "追従 v86"), encoding="utf-8")
    records, groups = baseline_data()
    render_dir = base/"motion-preview"
    rows = list(csv.reader((render_dir/"v85-motion-preview.csv").open(newline="")))
    raw = np.memmap(render_dir/"v85-motion-preview.rgb", mode="r", dtype=np.uint8).reshape(-1, HEIGHT, WIDTH, 3)
    sprites = list(csv.reader((base/"sprites.csv").open(newline="")))
    for key in records:
        name, frame = key["key"], key["frame"]
        index = groups[name][0]+frame
        before = raw[index]
        with Image.open(OLD/"motion-art"/key["illustration"]) as image:
            art = np.asarray(image.convert("RGB"))
        registered = registered_head(art, before) if name == "turncheck" else register_body(art, before)
        Image.fromarray(registered).save(work/f"{name}-{frame:03}-registered.png")
        if name == "turncheck":
            continue
        mask = region_mask(REGIONS[name, frame])
        flow, shade = correction(before, registered, mask)
        pose = round(float(rows[index][0]))
        for item, x, y, order, *ids in sprites:
            if len(ids) != 1 or order != "100" or abs(int(ids[0])-pose) >= 6:
                continue
            keep = (name == "shift" and item.startswith("Body") and int(y) < 646
                    or name != "shift" and item.startswith({"wave":"WaveJoined","explain":"ExplainJoined","bow":"BowJoined"}[name]))
            if keep:
                weight = float(ease(1-abs(int(ids[0])-pose)/6))
                adjust_sprite(work/f"{item}.png", int(x), int(y), flow, shade, weight, name == "shift")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base, args.work)
