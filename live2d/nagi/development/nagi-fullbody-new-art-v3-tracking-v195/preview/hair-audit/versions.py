from hair import frames,refs,keys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,cv2 as cv,subprocess
root=Path(__file__).resolve().parents[2]
prev=root.parent/root.name.replace('195','194')/'preview'
out=root/'preview'
cap=cv.VideoCapture(str(prev/'turn-v194.mp4'))
before=[cap.read()[1] for _ in range(97)]
font=ImageFont.truetype('meiryo.ttc',20)
bold=ImageFont.truetype('meiryob.ttc',25)
bg='#101d29'
def put(canvas,x,y,t,head=False):
 ImageDraw.Draw(canvas).text((x,y),t,font=bold if head else font,fill='#83e4d7' if head else '#eef4ff')
def triple(n):
 k=min(keys,key=lambda j:abs(j-n))
 return k,[Image.fromarray(im[:,:,::-1]) for im in [refs[k][0]['im'],before[n],frames[n]]]
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1568x750','-r','5','-i','-','-vf','fps=30','-c:v','libx264','-threads','4','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'art-versions.mp4')],stdin=subprocess.PIPE)
for n in range(97):
 k,imgs=triple(n)
 canvas=Image.new('RGB',(1568,750),bg)
 for j,label in enumerate(['原画　F%d　%.3f秒'%(k,k/30),'v194　F%d　%.3f秒'%(n,n/30),'v195　F%d　%.3f秒'%(n,n/30)]):
  put(canvas,12+j*520,10,label,True)
  canvas.paste(imgs[j].crop((64,80,576,736)),(8+j*520,55))
 put(canvas,12,715,'瀬尾凪　｜　顔の左右往復　　1/6 倍速　　左欄は最寄りの原画で切り替え　　時刻は単体動画基準')
 proc.stdin.write(canvas.tobytes())
proc.stdin.close()
assert proc.wait()==0
canvas=Image.new('RGB',(1320,1560),bg)
for j,t in enumerate(['原画（最寄り）','v194','v195']):put(canvas,24+435*j,14,t,True)
for r,(n,name,box) in enumerate([(15,'左の短い束',(175,180,374,312)),(50,'中央の先端',(203,173,430,318)),(59,'右の短い束',(225,176,451,305)),(64,'前髪の隙間',(247,170,466,311)),(83,'前髪・右耳',(228,173,478,361)),(47,'後ろ髪の筋',(132,285,508,436))]):
 k,imgs=triple(n)
 for j,im in enumerate(imgs):
  f=k if j==0 else n
  x=12+j*435;y=62+r*249
  put(canvas,x+8,y,'%s　F%d  %.3f秒'%(name,f,f/30))
  im=im.crop(box);z=min(424/im.width,207/im.height)
  im=im.resize((round(im.width*z),round(im.height*z)),Image.Resampling.LANCZOS)
  canvas.paste(im,(x+(424-im.width)//2,y+35))
canvas.save(out/'changes.jpg',quality=96)
