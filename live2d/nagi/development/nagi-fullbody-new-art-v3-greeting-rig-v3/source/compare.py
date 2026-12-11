"""Combine two Core captures produced from the identical camera and curves."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

SIZE=(640,960)
BG=(244,245,248)

def load(path):
    frame_size=640*960*3
    assert path.stat().st_size%frame_size==0
    return np.memmap(path,mode="r",dtype=np.uint8,shape=(path.stat().st_size//frame_size,960,640,3))

def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",size)

def audit(before,after,original,out):
    index=32
    art=Image.new("RGB",SIZE,BG)
    png=Image.open(original).convert("RGBA").resize((600,960),Image.Resampling.LANCZOS)
    art.paste(png,(20,0),png)
    crop=(98,139,365,442)
    w,h=crop[2]-crop[0],crop[3]-crop[1]
    board=Image.new("RGB",(3*w,h+82),BG)
    draw=ImageDraw.Draw(board)
    draw.text((board.width/2,12),"瀬尾凪「あいさつ」｜肩・脇・ひじ",font=font(20),anchor="mt",fill="#1b2c47")
    panels=[
        ("原画v3 · あいさつ03",art),
        ("v2 · 1.07秒",Image.fromarray(before[index])),
        ("v3 · 1.07秒",Image.fromarray(after[index])),
    ]
    for i,(label,image) in enumerate(panels):
        x=i*w
        board.paste(image.crop(crop),(x,67))
        draw.text((x+w/2,43),label,font=font(16),anchor="mt",fill="#273652")
    board.save(out/"source-and-rig-comparison.png",optimize=True)

def movie(before,after,out):
    board=Image.new("RGB",(1280,780),BG)
    draw=ImageDraw.Draw(board)
    draw.rectangle((0,0,1280,63),fill="#1b2539")
    draw.text((640,8),"瀬尾凪「あいさつ」｜同じ画角での修正前後",font=font(22),anchor="mt",fill="white")
    draw.text((320,38),"v2 修正前",font=font(17),anchor="mt",fill="white")
    draw.text((960,38),"v3 修正後",font=font(17),anchor="mt",fill="white")
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
             "-s","1280x780","-r","30","-i","-","-c:v","libx264","-crf","20","-preset","fast",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(out/"v2-v3-comparison.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for i,(prior,new) in enumerate(zip(before,after)):
            board.paste(Image.fromarray(prior).crop((0,8,640,685)),(0,65))
            board.paste(Image.fromarray(new).crop((0,8,640,685)),(640,65))
            draw.rectangle((0,742,1280,780),fill="#1b2539")
            draw.text((640,751),f"{i/30:.2f} 秒 · こまいろ日和 / CC BY 4.0",
                      font=font(17),anchor="mt",fill="white")
            encoder.stdin.write(board.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("ffmpeg failed")

def main():
    a=argparse.ArgumentParser()
    for key in ("before","after","original","out"):
        a.add_argument(key,type=Path)
    args=a.parse_args()
    before=load(args.before)
    after=load(args.after)
    if len(before)!=82 or before.shape!=after.shape:
        raise ValueError("Both models must be sampled at the same 82 times")
    audit(before,after,args.original,args.out)
    movie(before,after,args.out)

if __name__=="__main__":
    main()
