from pathlib import Path
import json,subprocess
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
p=Path(__file__).resolve().parent
data=(p/'index.html').read_text(encoding='utf8').split('const [names,framesData]=')[1].splitlines()[0]
names,frames=json.loads(data)
assert len(frames)==97 and sum(len(f['a']) for f in frames)==167
(p/'index.html').write_text((p/'template.txt').read_text(encoding='utf8').replace('FRAME_DATA',data),encoding='utf8')
@lru_cache(12)
def sheet(i):return Image.open(p/f'view-{i}.webp').convert('RGB')
def tile(i,mark=0):
 x=i%3*1024+mark*512;y=i%12//3*656
 a=sheet(i//12)
 assert y+656<=a.height
 return a.crop((x,y,x+512,y+656))
font=ImageFont.truetype('meiryo.ttc',19)
title=ImageFont.truetype('meiryob.ttc',25)
bg='#111d2b'
def label(x,y,t,b=False):ImageDraw.Draw(im).text((x,y),t,font=title if b else font,fill='#75e4d4' if b else '#eff6fc')
im=Image.new('RGB',(1280,1060),bg)
label(18,12,'凪  v195　｜　胸元の横髪と服の切り替え　　各コマの下は左右の髪の明度（0〜255）',True)
for j,n in enumerate([0,1,2,3,93,94,95,96]):
 x=16+j%4*314;y=65+j//4*495
 f=frames[n];label(x,y,f'F{n}   {n/30:.3f} 秒')
 im.paste(tile(f['im']).crop((126,346,386,588)).resize((299,278)),(x,y+34))
 im.paste(tile(f['im'],1).crop((126,384,386,484)).resize((299,115)),(x,y+314))
 label(x,y+435,'左 %.0f　右 %.0f　　切替層 %.0f%%'%(f['x'][8][0],f['x'][9][0],min(n,96-n,3)*100/3))
im.save(p/'locks.jpg',quality=95)
im=Image.new('RGB',(1440,1530),bg)
label(16,10,'凪  v195　｜　左端が原画、右３列は動画の連続コマ　　時刻は単体動画基準',True)
for row,(n,box,name) in enumerate([(15,(260,175,440,315),'右耳'),(53,(116,34,396,190),'前髪'),(63,(85,36,370,168),'光沢左'),(82,(85,36,370,168),'光沢左'),(82,(260,175,440,315),'右耳')]):
 r=min(frames[n]['a'],key=lambda t:abs(t[0]-n))
 for j,(i,k) in enumerate([(r[2],r[0])]+[(frames[m]['im'],m) for m in range(n-1,n+2)]):
  x=10+358*j;y=60+row*292
  label(x,y,name+('　原画 ' if not j else '　動画 ')+f'F{k}  {k/30:.3f}秒')
  t=tile(i).crop(box);t.thumbnail((350,245))
  scale=min(350/t.width,245/t.height)
  t=t.resize((round(t.width*scale),round(t.height*scale)))
  im.paste(t,(x+(350-t.width)//2,y+34))
im.save(p/'details.jpg',quality=95)
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1568x752','-r','5','-i','-','-vf','fps=30','-c:v','libx264','-threads','4','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(p/'review.mp4')],stdin=subprocess.PIPE)
for n,f in enumerate(frames):
 im=Image.new('RGB',(1568,752),bg)
 r=min(f['a'],key=lambda t:abs(t[0]-n))
 for j,(i,name) in enumerate([(r[2],f'最寄りの原画　F{r[0]}　{r[0]/30:.3f}秒'),(f['im'],f'凪 v195　F{n}　{n/30:.3f}秒'),(f['im'],'動画の色境界　緑＝影　橙＝光沢')]):
  label(8+520*j,10,name,True);im.paste(tile(i,int(j==2)),(8+520*j,55))
 label(10,717,'顔の左右往復　｜　1/6 倍速　　　原画は最寄りの時刻で切り替え　　桃＝推定外縁　水色＝その他の線　　　時刻は単体動画基準')
 proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
