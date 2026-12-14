"""Render explain v8 and v9 under the same camera and timing."""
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
    for x,label in ((360,"修正前 · 「説明」v8"),(1080,"修正後 · 「説明」v9")):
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
    indices=(14,22,23,24,25)
    pane_width,pane_height=223,205
    board=Image.new("RGB",(pane_width*len(indices),2*pane_height+132),"#f4f5f8")
    draw=ImageDraw.Draw(board)
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",n)
    draw.text((board.width/2,11),"「説明」｜0.77秒前後の袖の外縁",font=font(24),fill="#19243a",anchor="mt")
    for col,index in enumerate(indices):
        x=col*pane_width
        draw.text((x+pane_width/2,51),f"{index/FPS:.2f}秒",font=font(16),fill="#19243a",anchor="mt")
        for row,image in enumerate((before[index],after[index])):
            y=88+row*(pane_height+31)
            draw.text((x+8,y-19),("v8 修正前","v9 修正後")[row],font=font(13),fill="#19243a")
            arm=Image.fromarray(image).crop((190,296,264,374))
            scale=min(pane_width/arm.width,pane_height/arm.height)
            arm=arm.resize((round(arm.width*scale),round(arm.height*scale)),Image.Resampling.LANCZOS)
            board.paste(arm,(x+(pane_width-arm.width)//2,y))
    board.save(out/"outer-sleeve-comparison.png",optimize=True)


def measure_notch(base,work):
    # The crop lies just inside the sleeve edge. It excludes the dark outer
    # hair outline, which should remain visible behind the cloth.
    region=(209,340,215,349)
    local=tuple(i-origin for i,origin in zip(region,(96,198,96,198)))
    samples=[]
    for frame in (22,23,24):
        counts=[]
        for folder in (base,work):
            rgba=np.asarray(Image.open(folder/f"Explain{frame:02}.png").convert("RGBA").crop(local),
                            dtype=np.int16)
            r,_,b,a=rgba.transpose(2,0,1)
            counts.append(int(np.count_nonzero((a>128)&(r<125)&(b-r>10))))
        samples.append(dict(frame=frame,time_s=round(frame/FPS,3),v8=counts[0],v9=counts[1]))
    return dict(roi_in_art_coordinates=region,dark_navy_pixel_counts=samples)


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
    old_frames=frames(base,8,"before")
    new_frames=frames(work,9,"after")
    if not np.array_equal(new_frames[0],new_frames[-1]):
        raise ValueError("The new motion does not return to its idle drawing")
    fixed=list(range(22))+list(range(25,LAST+1))
    if not all(np.array_equal(old_frames[i],new_frames[i]) for i in fixed):
        raise ValueError("Pose images outside the palm turn changed")
    if not all(np.array_equal(before[347:],after[347:]) for before,after in zip(old_frames,new_frames)):
        raise ValueError("Pixels below the shoulder region changed")
    out.mkdir(parents=True,exist_ok=True)
    video(old_frames,new_frames,out)
    detail(old_frames,new_frames,out)
    report=dict(unchanged_core_frames=len(fixed),pixels_from_core_row_347_unchanged_all_frames=True,
                sleeve_notch=measure_notch(base,work))
    (out/"frame-comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
