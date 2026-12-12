"""Package and check the separated face assets in a fixed Cubism Core camera."""
import argparse
import math
from pathlib import Path
from shutil import copyfile
import subprocess
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
V9 = ROOT.with_name(ROOT.name.removesuffix("10") + "9")
V8 = ROOT.with_name(ROOT.name.removesuffix("10") + "8")
sys.path.insert(0, str(V8 / "source"))
from compare_expression_originals import BG, CREDIT, EXPRESSION_ART, audit, face_art, label, tile, tracking

OUT = ROOT / "preview"
ART_KEYS = (-16, -8, 0, 8, 16)
ANGLES = tuple(range(-16, 17, 4))
BOX = (233, 41, 412, 205)
EXPRESSIONS = ("通常顔", "少し考える", "静かに驚く", "安心して笑う")


def package(work):
    target = ROOT / "runtime"
    prior = V9 / "runtime"
    model = tracking.read(prior / (V9.name + ".model3.json"))
    refs = model["FileReferences"]
    refs["Moc"] = ROOT.name + ".moc3"
    textures = sorted(work.glob("texture_*.png"), key=lambda p: int(p.stem.split("_")[1]))
    refs["Textures"] = [p.name for p in textures]
    target.mkdir(exist_ok=True)
    for file in [work / refs["Moc"], *textures]:
        copyfile(file, target / file.name)
    names = [entry["File"] for entry in refs["Expressions"]]
    names.extend(entry["File"] for group in refs["Motions"].values() for entry in group)
    for name in names:
        (target / name).parent.mkdir(exist_ok=True)
        copyfile(prior / name, target / name)
    tracking.dump(target / (ROOT.name + ".model3.json"), model)
    return target


def presets(runtime):
    refs = tracking.read(next(runtime.glob("*.model3.json")))["FileReferences"]
    values = [{}]
    for entry in refs["Expressions"]:
        exp = tracking.read(runtime / entry["File"])
        values.append({p["Id"]: p["Value"] for p in exp["Parameters"]})
    return values


def angle_sheet(new):
    sheet = Image.new("RGB", (1770, 1065), BG)
    draw = ImageDraw.Draw(sheet)
    label(draw, 14, 9, "瀬尾凪　原画v2の5方向と中間4方向", 29)
    label(draw, 14, 47, "中間4方向の列は、隣り合う原画から補間したリグの描画です。", 17)
    for y, name in ((111, "原画v2"), (301, "通常顔"), (494, "少し考える"), (677, "静かに驚く"), (861, "安心して笑う")):
        label(draw, 12, y + 4, name, 14)
    for i, angle in enumerate(ANGLES):
        x = 98 + i * 185
        label(draw, x + 51, 81, f"{angle:+d}°" + (" 中間" if angle not in ART_KEYS else ""), 17)
        if angle in ART_KEYS:
            art = audit.aligned_reference(audit.STEMS[ART_KEYS.index(angle)])
            sheet.paste(tile(art, BOX, 175), (x, 111))
        for row, y in enumerate((301, 494, 677, 861)):
            im = Image.fromarray(new[row*len(ANGLES)+i])
            sheet.paste(tile(im, BOX, 175), (x, y))
    label(draw, 15, 1041, CREDIT, 14)
    sheet.save(OUT / "angle-keys-and-inbetweens.png", optimize=True)


def expressions_sheet(before, after):
    sheet = Image.new("RGB", (1140, 774), BG)
    draw = ImageDraw.Draw(sheet)
    label(draw, 15, 8, "瀬尾凪　正面の表情原画v2と試作v9・v10", 27)
    for y, name in ((78, "原画v2"), (304, "試作v9"), (530, "試作v10")):
        label(draw, 13, y, name, 16)
    for i, (name, stem) in enumerate(zip(EXPRESSIONS, EXPRESSION_ART, strict=True)):
        x = 111 + i*251
        label(draw, x, 52, name, 17)
        k = i*len(ANGLES)+ANGLES.index(0)
        pictures = (face_art(stem), Image.fromarray(before[k]), Image.fromarray(after[k]))
        for y, pic in zip((78,304,530), pictures, strict=True):
            sheet.paste(tile(pic, (258, 90, 389, 201), 240), (x, y))
    label(draw, 15, 746, CREDIT, 14)
    sheet.save(OUT / "expressions-original-v9-v10.png", optimize=True)


def parts_sheet():
    sheet = Image.new("RGB", (1030, 651), BG)
    draw = ImageDraw.Draw(sheet)
    label(draw, 12, 9, "顔向き原画v2から切り出したパーツ", 27)
    columns = ("fringe", "eye-screen-left", "eye-screen-right",
               "brow-screen-left", "brow-screen-right", "nose", "mouth")
    for j, caption in enumerate(("前髪", "画面左の目", "画面右の目", "画面左の眉", "画面右の眉", "鼻", "口")):
        label(draw, 86+j*132, 52, caption, 16)
    for i, (stem, angle) in enumerate(zip(audit.STEMS, ART_KEYS, strict=True)):
        y = 82+i*109
        label(draw, 13, y+21, f"{angle:+d}°", 18)
        for j, part in enumerate(columns):
            im = Image.open(ROOT / "parts" / f"{stem}-{part}.png")
            im.thumbnail((105, 98), Image.Resampling.LANCZOS)
            sheet.paste(im, (83+j*132+(105-im.width)//2,y+(98-im.height)//2), im)
    label(draw, 12, 628, CREDIT, 14)
    sheet.save(OUT / "separated-original-parts.png", optimize=True)


def sweep(presets_values):
    rows = []
    for i in range(156):
        u = i / 155
        x = -16 * math.sin(2*math.pi*u)
        rows.append((tracking.row(ParamAngleX=x), "正面から左右へ　通常顔"))
    for i in range(118):
        u = i / 117
        x = 16 * math.sin(2*math.pi*u)
        exp = presets_values[3]
        blink = min(1, abs(i-29)/6, abs(i-88)/6)
        rows.append((tracking.row(ParamAngleX=x, ParamEyeLOpen=blink, ParamEyeROpen=blink,
                                   ParamEyeBallX=.5*math.sin(4*math.pi*u),
                                   ParamMouthOpenY=.68*abs(math.sin(6*math.pi*u)), **exp),
                     "微笑み・まばたき・視線・口の開閉"))
    return rows


def movie(old, new, trace):
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
               "-pixel_format", "rgb24", "-video_size", "1040x608", "-framerate", "30", "-i", "-",
               "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
               str(OUT / "v9-v10-angle-sweep.mp4")]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for before, after, (row, title) in zip(old, new, trace, strict=True):
            page = Image.new("RGB", (1040, 608), BG)
            draw = ImageDraw.Draw(page)
            label(draw, 15, 13, title, 24)
            label(draw, 835, 19, f"角度X {row['ParamAngleX']:+.1f}°", 18)
            for x, name, frame in ((18, "試作v9", before), (532, "試作v10", after)):
                label(draw, x, 53, name, 20)
                page.paste(tile(Image.fromarray(frame), (218,40,428,254), 490), (x, 84))
            label(draw, 14, 585, CREDIT, 14)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the head-turn comparison")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("cubism", type=Path)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    work = args.work.resolve()
    OUT.mkdir(exist_ok=True)
    runtime = package(work)
    values = presets(runtime)

    def render(folder, rows, name, layer=None):
        previous = os.environ.get("JAVA_TOOL_OPTIONS")
        if layer:
            os.environ["JAVA_TOOL_OPTIONS"] = f"{previous or ''} -Dlayer={layer}".strip()
        try:
            return tracking.render(folder, rows, work, work, args.cubism, name)
        finally:
            if previous is None:
                os.environ.pop("JAVA_TOOL_OPTIONS",None)
            else:
                os.environ["JAVA_TOOL_OPTIONS"] = previous

    rows = [tracking.row(ParamAngleX=a,**exp) for exp in values for a in ANGLES]
    old = render(V9/"runtime", rows, "v10-v9-matrix")
    new = render(runtime, rows, "v10-matrix")
    angle_sheet(new)
    expressions_sheet(old, new)
    parts_sheet()
    eye_rows = [tracking.row(ParamAngleX=a, ParamEyeLOpen=o, ParamEyeROpen=o,
                             ParamEyeBallX=.6, ParamEyeBallY=-.5, ParamMouthOpenY=.4)
                for a in ANGLES for o in (0,.5,1)]
    eyes = render(runtime,eye_rows,"v10-eye-opacity","(Sclera|Iris).*")
    occupied = [int(np.any(frame!=(244,245,248),axis=2).sum()) for frame in eyes]
    for closed, half, opened in np.asarray(occupied).reshape(-1,3):
        if closed or not 0 < half < opened:
            raise RuntimeError("Eye masking failed at a keyed or intermediate angle")
    neutral = new[:len(ANGLES), 85:190, 249:400]
    midpoint_deltas = []
    for i in (1,3,5,7):
        pair = [int(np.any(neutral[i] != neutral[j],axis=2).sum()) for j in (i-1, i+1)]
        if min(pair)==0:
            raise RuntimeError("A midpoint is visually identical to an adjacent key")
        midpoint_deltas.append(pair)
    tracking.dump(OUT/"verification.json", {"yaw_keys_deg": list(ANGLES),
         "neutral_midpoint_changed_rgb_pixels_vs_adjacent": midpoint_deltas,
         "eyes_sclera_iris_isolated_pixels_closed_half_open": np.asarray(occupied).reshape(-1,3).tolist()})
    if not args.quick:
        trace = sweep(values)
        rows = [row for row,_ in trace]
        movie(render(V9/"runtime",rows,"v10-sweep-v9"),render(runtime,rows,"v10-sweep-v10"),trace)


if __name__ == "__main__":
    main()
