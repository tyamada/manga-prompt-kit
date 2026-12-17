from hair import *
from PIL import Image,ImageDraw,ImageFont
import subprocess
previous=out.parents[2]/'nagi-fullbody-new-art-v3-tracking-v191/preview'
video=cv.VideoCapture(str(previous/'turn-v191.mp4'))
old=[video.read()[1] for _ in range(97)]
video.release()
ink='#132338';accent='#91efd7'
font=ImageFont.truetype('meiryob.ttc',26)
small=ImageFont.truetype('meiryo.ttc',20)
def card(n):
 page=Image.new('RGB',(1440,884),ink);pen=ImageDraw.Draw(page)
 pen.text((34,18),f'瀬尾 凪　／　顔の左右往復　　F{n:02}　 {n/30:.3f} 秒',font=font,fill='white')
 pen.text((1405,21),'髪の輪郭　　原画と開発版の照合',font=small,fill=accent,anchor='rt')
 for j,(im,title) in enumerate(zip([refs[n][0]['im'],old[n],frames[n]],['原画　'+refs[n][0]['label'],'v191','v192'])):
  tile=cv.resize(im[74:698,119:529],(478,728),interpolation=cv.INTER_CUBIC)
  page.paste(Image.fromarray(tile[:,:,::-1]),(j*480+1,108))
  pen.text((j*480+30,64),title,font=font,fill=accent if j==2 else 'white')
 pen.text((30,846),'同時刻の単体動画と原画　　左右は画面基準　　1 秒ごとに次の原画へ進みます',font=small,fill='#c2d4e3')
 return page
with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x884','-r','1','-i','-','-vf','fps=30','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'art-versions.mp4')],stdin=subprocess.PIPE) as p:
 for n in keys[:-1]:
  page=card(n)
  p.stdin.write(page.tobytes())
assert p.returncode==0
cap=cv.VideoCapture(str(out/'art-versions.mp4'))
assert sum(cap.read()[0] for _ in range(1021))==1020
cap.release()
for name,ns,box in [('versions',[23,50,72,88],(142,89,360,585)),('tips',[17,23,50,64,67,72,78,83,94],(167,185,310,170)),('seams',[35,56,67,72,80,88],(131,281,380,176))]:
 x,y,w,h=box
 width=410;high=round(h*width/w)
 page=Image.new('RGB',(width*3,(high+41)*len(ns)),ink);pen=ImageDraw.Draw(page)
 for i,n in enumerate(ns):
  for j,(im,title) in enumerate(zip([refs[n][0]['im'],old[n],frames[n]],[f'原画　F{n}   {n/30:.3f} 秒','v191','v192'])):
   tile=cv.resize(im[y:y+h,x:x+w],(width,high),interpolation=cv.INTER_CUBIC)
   page.paste(Image.fromarray(tile[:,:,::-1]),(j*width,i*(high+41)+41))
   pen.text((j*width+14,i*(high+41)+6),title,font=small,fill=accent if j==2 else 'white')
 page.save(out/(name+'.jpg'),quality=96,subsampling=0)
