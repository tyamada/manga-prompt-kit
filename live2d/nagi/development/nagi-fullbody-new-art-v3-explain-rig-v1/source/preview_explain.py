"""Render the reference runtime and the new explain sequence at the same times."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
LAST = 84
SIZE = (640, 960)
NAME = "nagi-fullbody-new-art-v3-explain-rig-v1"


def render(cubism, work, moc, textures, param, values, label):
    samples = work / (label + ".csv")
    samples.write_text("".join(f"{value}\n" for value in values), encoding="ascii")
    raw = work / (label + ".rgb")
    command = [str(cubism/"jre/bin/java.exe"), f"-Djava.library.path={cubism/'dll64'}",
               "-cp", f"{work};{cubism/'lib/Live2DCubismCore.jar'}", "RenderComparison",
               str(moc), ",".join(str(p) for p in textures), str(samples), param]
    with raw.open("wb") as output:
        subprocess.run(command, stdout=output, check=True, cwd=work)
    return np.memmap(raw, mode="r", dtype=np.uint8, shape=(len(values), SIZE[1], SIZE[0], 3))


def video(before, after, out):
    background = "#f4f5f8"
    board = Image.new("RGB", (1440,840), background)
    draw = ImageDraw.Draw(board)
    font = lambda n: ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc", n)
    draw.rectangle((0,0,1439,82), fill="#19243a")
    draw.text((720,9),"瀬尾凪「説明」｜全身と右腕の拡大",font=font(24),fill="white",anchor="mt")
    for x,label in ((360,"修正前 · 全身原画v1"),(1080,"修正後 · 原画v3「説明」試作v1")):
        draw.text((x,48),label,font=font(20),fill="white",anchor="mt")
    command = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1440x840",
               "-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","19",
               "-movflags","+faststart",str(out/"explain-before-after.mp4")]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for n, pair in enumerate(zip(before,after)):
            for col,rgb in enumerate(pair):
                x = col*720
                image = Image.fromarray(rgb)
                board.paste(image.resize((436,654),Image.Resampling.LANCZOS),(x,89))
                crop = image.crop((95,200,320,558)).resize((270,430), Image.Resampling.LANCZOS)
                board.paste(crop,(x+446,178))
                draw.text((x+581,151),"右腕",font=font(17),fill="#19243a",anchor="mt")
            draw.line((719,83,719,792),fill="#d1d5df",width=2)
            draw.rectangle((0,792,1439,839),fill="#19243a")
            draw.text((720,802),f"{n/FPS:.2f} 秒   ·   こまいろ日和 / CC BY 4.0",
                      font=font(17),fill="white",anchor="mt")
            encoder.stdin.write(board.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Comparison video encoding failed")


def check_key_poses(frames, out):
    positions = [(4,"待機"),(14,"説明01"),(25,"説明02"),(36,"説明03"),(63,"説明04"),(84,"待機に復帰")]
    board = Image.new("RGB",(1224,520),"#f4f5f8")
    draw = ImageDraw.Draw(board)
    font = lambda n: ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",n)
    draw.text((612,8),"新しい「説明」｜Cubism Coreでの主要姿勢",font=font(23),fill="#19243a",anchor="mt")
    for col,(index,label) in enumerate(positions):
        x = col*204
        draw.text((x+102,51),f"{label} · {index/FPS:.2f}秒",font=font(15),fill="#19243a",anchor="mt")
        resized = Image.fromarray(frames[index]).crop((108,20,508,940))
        resized.thumbnail((202,432),Image.Resampling.LANCZOS)
        board.paste(resized,(x+(204-resized.width)//2,78))
    board.save(out/"explain-key-poses.png",optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "work", "out", "cubism"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    base, work, out, cubism = (getattr(args,k).resolve() for k in ("base","work","out","cubism"))
    sys.path.insert(0,str(base/"source"))
    from preview_runtime import sample
    runtime = base/"runtime/nagi-fullbody-new-art-v1"
    curve = json.loads((runtime/"explain.motion3.json").read_text(encoding="utf-8"))["Curves"][0]
    old_frames = render(cubism,work,runtime/"nagi-fullbody-new-art-v1.moc3",
                        sorted(runtime.glob("*.2048/*.png")),curve["Id"],
                        [sample(curve,n/FPS) for n in range(LAST+1)],"before")
    new_frames = render(cubism,work,work/(NAME+".moc3"),
                        sorted(work.glob("texture_*.png"),key=lambda p:int(p.stem.split("_")[-1])),
                        "ParamNagiExplainFrame",range(LAST+1),"after")
    if not np.array_equal(new_frames[0],new_frames[-1]):
        raise ValueError("The new motion does not return to its idle drawing")
    out.mkdir(parents=True,exist_ok=True)
    video(old_frames,new_frames,out)
    check_key_poses(new_frames,out)


if __name__ == "__main__":
    main()
