"""Compare the 85 Core frames of explain v7 with their fixed artwork references."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage

FPS = 30
LAST = 84
KEYS = (0, 4, 14, 25, 36, 50, 63, 76, 84)
NAMES = ("idle", "idle", "explain-01", "explain-02", "explain-03", "explain-03",
         "explain-04", "idle", "idle")
LABELS = {"idle":"待機", **{f"explain-{i:02}":f"説明{i:02}" for i in range(1,5)}}
BG = "#f4f5f8"
INK = "#172641"
SIZE = (640,960)
ARM_CROP = (116,193,304,573)
ARM_LAYERS = {"UpperSleeve_R","ForeSleeve_R","Cuff_R","Hand_R"}


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",size)


def reference(raw):
    scaled=raw.resize((600,960),Image.Resampling.LANCZOS)
    base=Image.new("RGB",SIZE,BG)
    base.paste(scaled,(20,0),scaled)
    return base


def stage(frame):
    for i,(a,b) in enumerate(zip(KEYS,KEYS[1:])):
        if a<=frame<b:
            return NAMES[i],NAMES[i+1],a,b
    return NAMES[-1],NAMES[-1],LAST,LAST


def load_arm_mask(parts,name):
    doc=PSDImage.open(parts/"psd"/f"{name}.psd")
    alpha=Image.new("L",(640,1024))
    for item in doc:
        if item.name not in ARM_LAYERS:
            continue
        layer=item.topil().convert("RGBA").getchannel("A")
        stamp=Image.new("L",alpha.size)
        stamp.paste(layer,(item.left,item.top))
        alpha=Image.fromarray(np.maximum(np.asarray(alpha),np.asarray(stamp)))
    mask=Image.new("L",SIZE)
    mask.paste(alpha.resize((600,960),Image.Resampling.LANCZOS),(20,0))
    return np.asarray(mask)>220


def video(frames, originals, out):
    canvas=Image.new("RGB",(1440,820),BG)
    draw=ImageDraw.Draw(canvas)
    draw.rectangle((0,0,1439,53),fill=INK)
    draw.text((720,11),"瀬尾凪「説明」v7｜原画と全区間を比較",font=font(25),fill="white",anchor="mt")
    command=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1440x820",
             "-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","19",
             "-movflags","+faststart",str(out/"explain-v7-versus-art.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for n,rgb in enumerate(frames):
            left,right,_,_=stage(n)
            captions=[f"原画 {LABELS[left]}", "Live2D 「説明」v7",f"原画 {LABELS[right]}"]
            for i,(caption,pic) in enumerate(zip(captions,(originals[left],Image.fromarray(rgb),originals[right]))):
                x=i*480
                draw.rectangle((x,54,x+479,775),fill=BG)
                draw.text((x+240,64),caption,font=font(21),fill=INK,anchor="mt")
                canvas.paste(pic.resize((332,498),Image.Resampling.LANCZOS),(x+145,145))
                arm=pic.crop(ARM_CROP)
                arm.thumbnail((137,263),Image.Resampling.LANCZOS)
                draw.rectangle((x+13,291,x+151,556),fill=BG,outline="#b3bdd0",width=1)
                canvas.paste(arm,(x+14,292))
                if i:
                    draw.line((x,55,x,774),fill="#d1d7e3",width=2)
            draw.rectangle((0,776,1439,819),fill=INK)
            text=f"{n/FPS:.2f}秒   ·   原画は区間の前後の静止画   ·   こまいろ日和 / CC BY 4.0"
            draw.text((720,786),text,font=font(17),fill="white",anchor="mt")
            encoder.stdin.write(canvas.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode comparison")


def excerpts(frames,originals,out):
    # Boxes in the 640×1024 artwork coordinate system. Use the same crop
    # for the two fixed reference poses and the selected model frame.
    picks=[
        (10,"ひじ上の袖のしわ",(195,275,277,382),(208,316,253,350)),
        (23,"上腕袖の外側",(177,307,258,422),(202,333,225,362)),
        (32,"ひじ下の後ろ髪",(174,343,255,453),(201,385,228,422)),
        (52,"戻し始めの袖下",(174,343,255,453),(198,390,223,422)),
        (61,"袖口の下の細い線",(168,347,256,461),(191,411,211,434)),
        (70,"ひじの外側と髪",(178,316,260,430),(209,339,228,364)),
    ]
    w,h=620,328
    board=Image.new("RGB",(2*w,3*h+55),BG)
    draw=ImageDraw.Draw(board)
    draw.text((board.width/2,10),"「説明」v7｜原画と差が残る箇所",font=font(26),fill=INK,anchor="mt")
    scale=.9375
    def core_box(bounds):
        return tuple(round(p*scale+(20 if i%2==0 else 0)) for i,p in enumerate(bounds))
    for k,(n,name,area,mark) in enumerate(picks):
        x,y=k%2*w,k//2*h+48
        left,right,_,_=stage(n)
        draw.text((x+w/2,y+5),f"{n/FPS:.2f}秒｜{name}",font=font(19),fill=INK,anchor="mt")
        captions=[f"原画 {LABELS[left]}","v7",f"原画 {LABELS[right]}"]
        crop=core_box(area)
        for i,(caption,pic) in enumerate(zip(captions,(originals[left],Image.fromarray(frames[n]),originals[right]))):
            x0=x+i*206
            draw.text((x0+103,y+38),caption,font=font(14),fill=INK,anchor="mt")
            image=pic.crop(crop)
            ratio=min(188/image.width,244/image.height)
            image=image.resize((round(image.width*ratio),round(image.height*ratio)),Image.Resampling.LANCZOS)
            u,v=x0+(206-image.width)//2,y+63
            board.paste(image,(u,v))
            if i==1:
                mx,my,mr,mb=core_box(mark)
                draw.rectangle((u+(mx-crop[0])*ratio,v+(my-crop[1])*ratio,
                                u+(mr-crop[0])*ratio,v+(mb-crop[1])*ratio),outline="#cc332f",width=2)
    board.save(out/"explain-v7-art-excerpts.png",optimize=True)


def main():
    args=argparse.ArgumentParser(description=__doc__)
    for name in ("art","parts","capture","out"):
        args.add_argument(name,type=Path)
    cfg=args.parse_args()
    cfg.out.mkdir(parents=True,exist_ok=True)
    frames=np.memmap(cfg.capture,dtype=np.uint8,mode="r",shape=(LAST+1,960,640,3))
    originals={n:reference(Image.open(cfg.art/f"{n}.png").convert("RGBA")) for n in dict.fromkeys(NAMES)}
    stats=[]
    for idx in (0,14,25,36,63,84):
        name=NAMES[KEYS.index(idx)]
        delta=np.abs(frames[idx].astype(np.int16)-np.asarray(originals[name]).astype(np.int16))
        mask=load_arm_mask(cfg.parts,name)
        stats.append(dict(frame=idx,time_s=round(idx/FPS,3),art=name,
                          arm_average_absolute_rgb_difference=round(float(delta[mask].mean()),2),
                          arm_pixels_with_rgb_max_diff_at_most_12_percent=round(float(
                              (delta[mask].max(axis=1)<=12).mean()*100),1)))
    report={"core_render_samples":len(frames),"render_fps":FPS,
            "start_and_end_equal":bool(np.array_equal(frames[0],frames[-1])),
            "hold_matches_start_of_hold":all(np.array_equal(frames[36],frames[i]) for i in range(36,51)),
            "art_is_fixed_reference_per_interval":True,"pose_arm_raster_comparison":stats}
    (cfg.out/"comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    excerpts(frames,originals,cfg.out)
    video(frames,originals,cfg.out)


if __name__=="__main__":
    main()
