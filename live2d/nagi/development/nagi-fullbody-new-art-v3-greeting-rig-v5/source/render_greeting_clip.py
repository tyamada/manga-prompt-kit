from pathlib import Path
import json, subprocess, sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

work=Path.cwd()
cubism=Path(sys.argv[1])
out=Path(sys.argv[2])
def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc",size)
info=json.loads((work/"frame-info.json").read_text())
java=[str(cubism/"jre/bin/java.exe"),"-Djava.library.path="+str(cubism/"dll64"),
      "-cp",".;"+str(cubism/"lib/Live2DCubismCore.jar"),"RenderComparison","greeting.moc3",
      ",".join(str(p) for p in sorted(work.glob("texture_*.png"))),"frames.csv",
      ",".join(info["parameters"])]
rgb=work/"greeting-full.rgb"
with rgb.open("wb") as sink:
    subprocess.run(java,stdout=sink,check=True)
frames=np.memmap(rgb,mode="r",dtype=np.uint8,shape=(rgb.stat().st_size//(640*960*3),960,640,3))
if len(frames)!=82 or not np.array_equal(frames[0],frames[-1]):
    raise ValueError("Failed to return to the exact idle view")
bg=np.array([244,245,248],dtype=np.int16)
feet=[bool(np.array_equal(f[716:],frames[0,716:])) for f in frames]
if not all(feet):
    raise ValueError("Lower legs moved in the greeting")
bounds=[]
for frame in frames:
    fg=np.max(np.abs(frame.astype(np.int16)-bg),axis=2)>14
    y,x=np.where(fg)
    bounds.append([int(x.min()),int(y.min()),int(x.max()),int(y.max())])
if any(x[0]<24 or x[2]>=616 for x in bounds):
    raise ValueError("Motion touched the horizontal render edge")
surface=Image.new("RGB",(1200,980),"#f4f5f8")
draw=ImageDraw.Draw(surface)
draw.rectangle((0,0,1200,60),fill="#18233a")
draw.text((600,12),"瀬尾凪 | 原画v3「あいさつ」回転デフォーマ試作",font=font(26),fill="white",anchor="mt")
draw.text((228,63),"全身",font=font(19),fill="#18233a",anchor="mt")
draw.text((807,63),"右肩・ひじ・袖口と手",font=font(19),fill="#18233a",anchor="mt")
draw.text((600,943),"こまいろ日和 / CC BY 4.0",font=font(19),fill="#18233a",anchor="mt")
cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
     "-s","1200x980","-r","30","-i","-","-c:v","libx264","-preset","fast","-crf","19","-pix_fmt",
     "yuv420p","-movflags","+faststart",str(out/"greeting-playback.mp4")]
encoder=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for frame in frames:
    im=Image.fromarray(frame)
    full=im.resize((560,840),Image.Resampling.LANCZOS)
    zoom=im.crop((12,88,425,560)).resize((600,686),Image.Resampling.LANCZOS)
    surface.paste(full,(0,90))
    surface.paste(zoom,(568,123))
    encoder.stdin.write(surface.tobytes())
encoder.stdin.close()
if encoder.wait():
    raise RuntimeError("FFmpeg failed")
sheet=Image.new("RGB",(1440,930),"#f4f5f8")
d=ImageDraw.Draw(sheet)
d.text((720,15),"あいさつ | 上げ始め・ひじの曲げ・手振り・戻り",font=font(24),fill="#18233a",anchor="mt")
times=[0,9,16,23,32,36,42,47,54,62,72,81]
for j,i in enumerate(times):
    x,y=(j%6)*240,(j//6)*432+50
    im=Image.fromarray(frames[i]).crop((12,90,437,700))
    im.thumbnail((235,405),Image.Resampling.LANCZOS)
    sheet.paste(im,(x+(240-im.width)//2,y+22))
    d.text((x+120,y+1),f"{i/30:.2f} 秒",font=font(17),fill="#1c2b41",anchor="mt")
sheet.save(out/"greeting-key-poses.png",optimize=True)
(out/"core-verification.json").write_text(json.dumps({
    "frames":len(frames),"render_fps":30,"curve_fps":60,"identical_start_and_end":True,
    "identical_lower_legs":True,"leftmost_foreground_px":min(x[0] for x in bounds),
    "rightmost_foreground_px":max(x[2] for x in bounds),
    "right_arm":"NagiV3Body -> NagiV3ShoulderR -> NagiV3ElbowR -> NagiV3WristR",
    "left_arm":"NagiV3Body -> NagiV3ShoulderL -> NagiV3ElbowL -> NagiV3WristL",
},indent=2)+"\n")
