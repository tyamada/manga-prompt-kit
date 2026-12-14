"""Refine the thinking eyebrows at the original foreground hair boundary."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v19/source"))
from prepare_v19 import inputs

SCALE = .9375
TURN_X, TURN_Y = 207, 39
BROW_BOX = (276, 112, 373, 129)


def brow_ink(path):
    # The arch is centered on the moving eyebrow's pivot.
    supersample = 8
    img = Image.new("RGBA", (26 * supersample, 10 * supersample))
    draw = ImageDraw.Draw(img)
    points = [(round((2 + 22*t)*supersample),
               round((6.3 - 2.75*np.sin(np.pi*t) - .30*t)*supersample))
              for t in np.linspace(0, 1, 61)]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        width = round(supersample * (.5 + .85 * np.sin(np.pi*(i+2)/64)))
        draw.line((a, b), fill=(62, 52, 65, 252), width=width)
    img.resize((26, 10), Image.Resampling.LANCZOS).save(path)


def preserve_brow_ink(matte, xx, yy, angle, offsets):
    """Reserve the visible paths of the reference brow beneath the fringe."""
    ix = SCALE * np.interp(angle, offsets[:, 0], offsets[:, 5])
    iy = SCALE * np.interp(angle, offsets[:, 0], offsets[:, 6])
    u = (xx - ix - 302) / 12
    # Draw the flatter screen-left eyebrow in the skin gaps at both keys.
    y50 = 119.1 - .12 * u
    y100 = 121.15 - .20 * u
    distance = np.minimum(abs(yy - iy - y50), abs(yy - iy - y100))
    corridor = np.clip(1 - distance / 1.65, 0, 1) * np.clip((1.17 - abs(u)) / .24, 0, 1)
    matte *= 1 - .88 * corridor


def brow_cleanup(base, work):
    """Erase baked thin brow strokes where skin brackets them vertically."""
    anchor = np.loadtxt(base / "turn-features.csv", delimiter=",")
    offsets = anchor[np.abs(anchor[:, 0]) <= 16]
    with (base / "turn-plates.csv").open(newline="", encoding="ascii") as stream:
        plates = list(csv.reader(stream))
    xx, yy = np.meshgrid(np.arange(231) + TURN_X, np.arange(202) + TURN_Y)
    for index, raw_angle in plates:
        angle = float(raw_angle)
        with Image.open(base / f"TurnHead{index}.png") as f:
            head = np.array(f.convert("RGBA"))
        with Image.open(base / f"TurnFringe{index}.png") as f:
            fringe = np.array(f.convert("RGBA"))
        rgb = head[..., :3].copy()
        red, green, blue = np.moveaxis(rgb.astype(np.int16), 2, 0)
        skin = ((red > 171) & (red-green > 12) & (red-blue > 13) & (head[..., 3] > 150))
        vertical = np.ones((5, 1), dtype=np.uint8)
        above = cv2.dilate(skin.astype(np.uint8), vertical, anchor=(0, 4)).astype(bool)
        below = cv2.dilate(skin.astype(np.uint8), vertical, anchor=(0, 0)).astype(bool)
        brow_band = np.zeros(skin.shape, dtype=bool)
        for x, col in ((299, 5), (345, 7)):
            shift_x = SCALE * np.interp(angle, offsets[:, 0], offsets[:, col])
            shift_y = SCALE * np.interp(angle, offsets[:, 0], offsets[:, col+1])
            brow_band |= ((abs(xx - (x + shift_x)) < 20) &
                          (yy > 116 + shift_y) & (yy < 129 + shift_y))
        ink = brow_band & above & below & (red < 191)
        ink &= (head[..., 3] > 158)
        # A long, dark strand is hair, even at the edge of the eyebrow region.
        hair = (~skin & (red < 152)).astype(np.uint8)
        strands = cv2.morphologyEx(hair, cv2.MORPH_OPEN, np.ones((8, 1), np.uint8)).astype(bool)
        ink &= ~strands
        edge = cv2.dilate(ink.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        edge &= brow_band & above & below & ~strands
        donors = (skin & ~edge).astype(np.float32)
        mass = cv2.GaussianBlur(donors, (0, 0), 2.7)
        weighted = cv2.GaussianBlur(rgb.astype(np.float32) * donors[..., None], (0, 0), 2.7)
        cleaned = np.rint(weighted / np.maximum(mass[..., None], .001)).clip(0, 255).astype(np.uint8)
        matte = cv2.GaussianBlur(edge.astype(np.float32), (3, 3), .45)
        matte *= (~strands & (head[..., 3] > 158))
        # A detached brow-colored fleck in the fringe uses the same repair.
        matte[(fringe[..., 3] > 225) & ~ink & ~skin] = 0
        preserve_brow_ink(matte, xx, yy, angle, offsets)
        rgba = np.dstack((cleaned, np.rint(matte * 255).astype(np.uint8)))
        tile = Image.fromarray(rgba).crop((BROW_BOX[0]-TURN_X, BROW_BOX[1]-TURN_Y,
                                         BROW_BOX[2]-TURN_X, BROW_BOX[3]-TURN_Y))
        tile.save(work / f"ThinkSkin{index}.png", optimize=True)


def prepare(base, work):
    work.mkdir(parents=True, exist_ok=True)
    for name in [*inputs(base), "bow-ear-offsets.csv", "bow-lid-ink.csv"]:
        copyfile(base / name, work / name)
    brow_ink(work / "ThinkBrow.png")
    brow_cleanup(base, work)
    source = (base / "TrackingModel.java").read_text(encoding="utf-8")
    java = Path(__file__).with_name("thinking_geometry.java").read_text(encoding="utf-8")
    source = source.replace("tracking-v77", "tracking-v79").replace("追従 v77", "追従 v79")
    source = source.replace("    void eye(String side", java + "\n    void eye(String side")
    source = source.replace("BuildNagi.Key surprise,BuildNagi.Key bowClose) throws Exception {\n        var sclera",
                            "BuildNagi.Key surprise,BuildNagi.Key bowClose,BuildNagi.Key thinking) throws Exception {\n"
                            "        var aperturePlace=thinkEyeWarp(side,place,open,thinking);\n        var sclera")
    for art, mesh in (("sclera", "Sclera"), ("lash", "Lash"), ("lower", "EyeLower")):
        line = next(line for line in source.splitlines() if f"var {art}=face(" in line)
        source = source.replace(line, line.replace(",place);", ",aperturePlace);"))
    source = source.replace("List.of(gx,gy,open,bowClose),151", "List.of(gx,gy,open,bowClose,thinking),151")
    source = source.replace("xy[i+1]+=v.get(1)*3.4f;",
                            "xy[i+1]+=v.get(1)*3.4f+thinkEyeShift(side,v.get(4))[0]*fade(v.get(2)/.75f);"
                            "xy[i]+=thinkEyeShift(side,v.get(4))[3]*fade(v.get(2)/.75f);")
    source = source.replace("BuildNagi.Key value,BuildNagi.Key yaw) throws Exception {\n        var brow",
                            "BuildNagi.Key value,BuildNagi.Key yaw,BuildNagi.Key thinking) throws Exception {\n        var brow")
    source = source.replace("featureForms(brow,List.of(value,yaw),155","featureForms(brow,List.of(value,yaw,thinking),155")
    before = "            return 1f;\n        });\n    }\n\n    void mouth"
    after = "            return 1-fade(v.get(2)/.45f);\n        });\n"
    after += "        thinkingBrow(side,place,yaw,thinking);\n    }\n\n    void mouth"
    source = source.replace(before, after)
    source = source.replace("BuildNagi.Key pose,CDeformerGuid parent) throws Exception {\n        var samples",
                            "BuildNagi.Key pose,CDeformerGuid parent,BuildNagi.Key thinking) throws Exception {\n        var samples")
    source = source.replace("            for(String layer:List.of(\"Head\",\"Fringe\")){",
                            "            thinkSkin(source,keys,gate,frameKeys,parent,thinking);\n"
                            "            for(String layer:List.of(\"Head\",\"Fringe\")){")
    source = source.replace("        turnPlates(affectEye,poses,featuresTilt);",
                            "        var thinking=withValues(BuildNagi.parameter(model,\"ParamNagiThinking\",\"考える目と眉\",0,1,0),0,.5f,1);\n"
                            "        turnPlates(affectEye,poses,featuresTilt,thinking);")
    source = source.replace("affectEye,surprise,bowClose);","affectEye,surprise,bowClose,thinking);")
    source = source.replace("browR,affectEye);","browR,affectEye,thinking);").replace("browL,affectEye);","browL,affectEye,thinking);")
    (work / "TrackingModel.java").write_text(source, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_v77", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    prepare(args.base_v77, args.work)
