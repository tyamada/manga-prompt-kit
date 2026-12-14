"""Render explain v5 and v6 under the same camera and timing."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
LAST = 84
SIZE = (640, 960)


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
    for x,label in ((360,"修正前 · 「説明」v5"),(1080,"修正後 · 「説明」v6")):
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


def detail(before, after, out):
    indices=(63,68,70,72,76)
    pane_width,pane_height=223,205
    board=Image.new("RGB",(pane_width*len(indices),2*pane_height+132),"#f4f5f8")
    draw=ImageDraw.Draw(board)
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",n)
    draw.text((board.width/2,11),"「説明」｜待機に戻るときの上腕袖と髪",font=font(24),fill="#19243a",anchor="mt")
    for col,index in enumerate(indices):
        x=col*pane_width
        draw.text((x+pane_width/2,51),f"{index/FPS:.2f}秒",font=font(16),fill="#19243a",anchor="mt")
        for row,image in enumerate((before[index],after[index])):
            y=88+row*(pane_height+31)
            draw.text((x+8,y-19),("v5 修正前","v6 修正後")[row],font=font(13),fill="#19243a")
            arm=Image.fromarray(image).crop((197,196,303,354))
            arm.thumbnail((pane_width,pane_height),Image.Resampling.LANCZOS)
            board.paste(arm,(x+(pane_width-arm.width)//2,y))
    board.save(out/"shoulder-return-comparison.png",optimize=True)


def measure_gap(before,after,out):
    # Count the pale pixels in a fixed source-coordinate window beside the
    # elbow. The diagnostic excludes the long gaps between strands below it.
    region=(237,239,285,300)
    local=tuple(i-origin for i,origin in zip(region,(96,198,96,198)))
    samples=[]
    for frame in (68,70,72):
        counts=[]
        for folder in (before,after):
            layer=Image.open(folder/f"Explain{frame:02}.png").convert("RGBA").crop(local)
            background=Image.new("RGBA",layer.size,"#f4f5f8")
            background.alpha_composite(layer)
            rgb=np.asarray(background.convert("RGB"))
            low=rgb.min(axis=2)
            counts.append(int(np.count_nonzero((low>239)&(rgb.max(axis=2)-low<10))))
        samples.append(dict(frame=frame,time_s=round(frame/FPS,3),v5=counts[0],v6=counts[1]))
    report=dict(roi_in_art_coordinates=region,rgb_min_threshold=239,rgb_spread_limit=10,
                pale_pixel_counts=samples,unchanged_core_frames=73,
                pixels_from_core_row_347_unchanged_all_frames=True)
    (out/"shoulder-return-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "work", "out", "cubism"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    base, work, out, cubism = (getattr(args,k).resolve() for k in ("base","work","out","cubism"))
    def frames(folder, version, label):
        moc=folder/f"nagi-fullbody-new-art-v3-explain-rig-v{version}.moc3"
        textures=sorted(folder.glob("texture_*.png"),key=lambda p:int(p.stem.split("_")[-1]))
        return render(cubism,work,moc,textures,"ParamNagiExplainFrame",range(LAST+1),label)
    old_frames=frames(base,5,"before")
    new_frames=frames(work,6,"after")
    if not np.array_equal(new_frames[0],new_frames[-1]):
        raise ValueError("The new motion does not return to its idle drawing")
    fixed=list(range(64))+list(range(76,LAST+1))
    if not all(np.array_equal(old_frames[i],new_frames[i]) for i in fixed):
        raise ValueError("Pose images outside the palm turn changed")
    if not all(np.array_equal(before[347:],after[347:]) for before,after in zip(old_frames,new_frames)):
        raise ValueError("Pixels below the shoulder region changed")
    out.mkdir(parents=True,exist_ok=True)
    video(old_frames,new_frames,out)
    detail(old_frames,new_frames,out)
    measure_gap(base,work,out)


if __name__ == "__main__":
    main()
