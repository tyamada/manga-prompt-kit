from pathlib import Path
import cv2 as cv,numpy as np,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,phase,art
def norm(p,i):
 if p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
caps=[cv.VideoCapture(str(p/'preview/psd.mp4')) for p in [d.parents[3]/'psd-sleeve-depth',d.parents[2]]]
import subprocess as sp
from PIL import Image,ImageFont,ImageDraw
font=ImageFont.truetype('meiryo.ttc',20)
enc=sp.Popen([sys.argv[1],'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x440','-r','10','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(d/'waist.mp4')],stdin=sp.PIPE)
times=[i for i in refs if 198<=i<=278]
for i in range(279):
 for c in caps:assert c.grab()
 if i<198:continue
 k=min(times,key=lambda t:abs(t-i))
 pics=[norm(refs[k][0][1],k)]+[c.retrieve()[1][80:,:640] for c in caps]
 out=Image.new('RGB',(1440,440),'#21283d')
 for j,(label,pic) in enumerate(zip(['原画','前版','今回'],pics)):
    t=k if j==0 else i
    out.paste(Image.fromarray(pic[293:489,200:440,::-1]).resize((480,392),Image.Resampling.LANCZOS),(480*j,48))
    ImageDraw.Draw(out).text((480*j+12,8),f'{label}　{(t-198)/30:.3f}秒　F{t}'+('　1/3倍速' if j==2 else ''),font=font,fill='white' if j!=2 else '#a4f9de')
 enc.stdin.write(out.tobytes())
enc.stdin.close()
assert enc.wait()==0
v=cv.VideoCapture(str(d/'waist.mp4'))
assert all(v.read()[0] for i in range(81)) and not v.read()[0]
