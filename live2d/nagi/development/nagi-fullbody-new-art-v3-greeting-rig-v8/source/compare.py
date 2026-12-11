"""Compare two Core captures sampled with the same camera and timing."""
import argparse
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

BG=(244,245,248)

def load(path):
    frame_size=640*960*3
    assert path.stat().st_size%frame_size==0
    return np.memmap(path,mode="r",dtype=np.uint8,shape=(path.stat().st_size//frame_size,960,640,3))

def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",size)

def movie(before,after,out):
    board=Image.new("RGB",(1280,780),BG)
    draw=ImageDraw.Draw(board)
    draw.rectangle((0,0,1280,63),fill="#1b2539")
    draw.text((640,8),"瀬尾凪「あいさつ」｜同じ画角での修正前後",font=font(22),anchor="mt",fill="white")
    draw.text((320,38),"v7 修正前",font=font(17),anchor="mt",fill="white")
    draw.text((960,38),"v8 修正後",font=font(17),anchor="mt",fill="white")
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
             "-s","1280x780","-r","30","-i","-","-c:v","libx264","-crf","20","-preset","fast",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(out/"v7-v8-comparison.mp4")]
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
    for key in ("before","after","out"):
        a.add_argument(key,type=Path)
    args=a.parse_args()
    before=load(args.before)
    after=load(args.after)
    if len(before)!=82 or before.shape!=after.shape:
        raise ValueError("Both models must be sampled at the same 82 times")
    movie(before,after,args.out)

if __name__=="__main__":
    main()
