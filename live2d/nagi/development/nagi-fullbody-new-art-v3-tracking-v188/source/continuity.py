"""Render the v188 review from the verified Core sequence and approved narration."""
from pathlib import Path
import sys,subprocess as sp,numpy as np,cv2 as cv,json
from PIL import Image,ImageFont,ImageDraw
raw,voice=map(Path,sys.argv[1:])
preview=Path(__file__).resolve().parents[1]/'preview'
movie=preview/'continuity-v188-ritsu.mp4'
frames=np.memmap(raw,dtype='uint8',mode='r',shape=(567,960,640,3))
assert raw.stat().st_size==frames.nbytes
stages=[(0,'待機'),(15,'手を振る'),(105,'説明'),(198,'お礼'),(287,'左右の重心移動'),(398,'顔の左右往復'),(504,'口の開閉')]
def font(size,bold=False):
 return ImageFont.truetype('meiryob.ttc' if bold else 'meiryo.ttc',size)
title,small,body=font(31,True),font(17),font(21,True)
navy='#1d2945'
mint='#82e3d1'
def panel(k):
 im=Image.new('RGB',(960,960),navy)
 d=ImageDraw.Draw(im)
 d.text((26,36),f'{k:02} / 06',font=body,anchor='lm',fill=mint)
 d.text((146,36),stages[k][1],font=title,anchor='lm',fill='white')
 d.text((932,36),'瀬尾 凪    /    v188',font=body,anchor='rm',fill='white')
 d.text((26,929),'瀬尾凪  /  こまいろ日和  /  CC BY 4.0     ·     VOICEVOX:波音リツ',font=small,anchor='lm',fill='#e2e8f4')
 return np.array(im)
panels=list(map(panel,range(7)))
def render(i):
 k=max(j for j,(start,_) in enumerate(stages) if start<=i)
 canvas=np.empty((960,1600,3),np.uint8)
 canvas[:,:640]=frames[i]
 q=canvas[:,640:]
 q[:]=panels[k]
 face=k>=5
 crop=frames[i,16:256,176:464] if face else frames[i,0:500,20:620]
 q[72:872]=cv.resize(crop,(960,800),interpolation=cv.INTER_LANCZOS4)
 q[872:879]=(75,91,118)
 q[872:879,:round(960*(i+1)/567)]=(130,227,209)
 for f,_ in stages[1:]:
  x=round(960*f/567)
  q[872:879,x:x+3]=(29,41,69)
 cv.putText(q,f'{i/30:06.3f} s    F{i:03}',(680,937),cv.FONT_HERSHEY_SIMPLEX,.82,(230,241,255),2,cv.LINE_AA)
 return canvas
with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x960','-r','30','-i','-','-i',str(voice),'-af','apad','-t','18.9','-c:v','libx264','-preset','fast','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-metadata','artist=こまいろ日和 / VOICEVOX:波音リツ','-movflags','+faststart',str(movie)],stdin=sp.PIPE) as proc:
 for i in range(567):proc.stdin.write(render(i).tobytes())
 proc.stdin.close()
 assert proc.wait()==0
cap=cv.VideoCapture(str(movie))
assert cap.get(cv.CAP_PROP_FPS)==30
errors=[]
for i in range(567):
 ok,bgr=cap.read()
 assert ok and bgr.shape==(960,1600,3)
 err=cv.absdiff(bgr,render(i)[:,:,::-1])
 errors.append([round(float(err[:,:640].mean()),3),round(float(err[:,640:].mean()),3)])
assert not cap.read()[0] and np.max(errors)<5
def audio(path):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vn','-ar','24000','-ac','1','-f','s16le','-']),'<i2').astype('float32')
a,b=map(audio,(voice,movie))
assert len(a)==312064 and len(b)>=453600 and np.max(np.abs(b[320000:]))<5
lags=[]
for sec in [1,5,10]:
 j=sec*24000
 lags.append(int(cv.matchTemplate(b[j-1200:j+25200,None],a[j:j+24000,None],cv.TM_CCORR_NORMED).argmax())-1200)
assert lags==[0]*3,lags
report=dict(fps=30,frames=len(errors),duration=18.9,stages=stages,max_rgb_mae=np.max(errors,axis=0).tolist(),audio_hz=24000,voice_samples=len(a),lags_samples_at_1_5_10s=lags)
print(report)
(preview/'continuity-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
