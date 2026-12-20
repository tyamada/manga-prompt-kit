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
import csv
from PIL import Image,ImageFont,ImageDraw
import subprocess
from audit import target
font=ImageFont.truetype('meiryo.ttc',21)
large=ImageFont.truetype('meiryob.ttc',26)
zones=[(33,45,15,120,235,'あいさつ　左肘'),(130,141,105,63,241,'説明　左手'),(205,268,198,273,325,'お礼　右前腕'),(305,324,287,274,210,'重心移動　右上腕')]
movie=d/'focus.mp4'
enc=subprocess.Popen([sys.argv[1],'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1200x510','-r','6','-i','-','-an','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
count=0
for i in range(325):
    for v in caps:assert v.grab()
    for first,last,start,x,y,label in zones:
        if not first<=i<=last:continue
        j=min(target(i)[1],key=lambda k:abs(i-k))
        pic=norm(refs[j][0][1],j)
        board=Image.new('RGB',(1200,510),'#142235')
        draw=ImageDraw.Draw(board)
        draw.text((22,8),label,font=large,fill='#fcfbf6')
        draw.text((1168,25),f'動作 {(i-start)/30:.3f}秒    F{i}    1/5 倍速',anchor='rm',font=font,fill='#bdd3dc')
        for k,(fr,text) in enumerate(zip([pic]+[v.retrieve()[1][80:,:640] for v in caps],[f'原画  F{j}','前版','今回'])):
            crop=Image.fromarray(cv.cvtColor(fr[y:y+200,x:x+200],cv.COLOR_BGR2RGB))
            board.paste(crop.resize((396,396),Image.Resampling.BICUBIC),(400*k+2,55))
            draw.text((400*k+200,477),text,font=large,anchor='mm',fill='#8be4d1' if k==2 else '#fcfbf6')
        if i in (39,136,225,315):board.save(d/f'focus-{i}.png')
        enc.stdin.write(board.tobytes())
        count+=1
enc.stdin.close()
assert enc.wait()==0 and count==109
subprocess.run([sys.argv[1],'-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
