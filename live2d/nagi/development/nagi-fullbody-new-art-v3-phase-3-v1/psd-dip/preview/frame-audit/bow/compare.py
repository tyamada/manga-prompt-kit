from pathlib import Path
import cv2 as cv,numpy as np,sys,csv
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
sys.path.insert(0,str(dst.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import art,target,refs,idle
def norm(p):
 if p==idle:
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,2),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
cap=cv.VideoCapture(str(Path(sys.argv[1])/'psd.mp4'))
for i in range(198):assert cap.grab()
frames={i:cap.read()[1][80:,:640]for i in range(198,279)}
cap.release()
cache={}
def ref(p):
 if p not in cache:cache[p]=norm(p)
 return cache[p]
import subprocess as sp
def crown(im):return int(np.flatnonzero((im[:300,285:360,2]<125).sum(1)>=3)[0])
def span(im,y):
 x=np.where(im[y,210:431,2]<125)[0]
 return int(np.ptp(x)+1)
def panel(img):return Image.fromarray(img[32:320,210:434,::-1]).resize((448,576),Image.Resampling.BICUBIC)
font=ImageFont.truetype('meiryob.ttc',19)
def board(pics):
 im=Image.new('RGB',(448*len(pics),620),'#19263c')
 d=ImageDraw.Draw(im)
 for c,(title,pic) in enumerate(pics):
    im.paste(panel(pic),(448*c,44))
    d.text((448*c+12,9),title,fill='#94f2dd' if 'モデル' in title else '#ffffff',font=font)
 return im
def labelled(j):return [(f'原画 F{j}   '+label,ref(path))for label,path in refs[j]]
def model(i):return f'モデル F{i}     動作 {(i-198)/30:.3f} 秒',frames[i]
def write(name,rows):
 with (dst/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
out=sp.Popen([sys.argv[2],'-v','error','-y','-f','rawvideo','-s','1344x620','-r','30','-pix_fmt','rgb24','-i','-','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(dst/'bow.mp4')],stdin=sp.PIPE)
rows=[['F','動作秒','通し秒','原画F','原画','原画頭頂','モデル頭頂','原画頭頂下60幅','モデル頭頂下60幅','頭部周辺RGB差','頭頂から80pxのRGB差','耳と顔周辺RGB差']]
overview=[]
for i,m in frames.items():
 js=target(i)[1]
 ps=[pair for j in js for pair in labelled(j)]
 out.stdin.write(board([ps[0],model(i),ps[-1]]).tobytes())
 if i in refs:
    if len(refs[i])>1:board([*ps,model(i)]).save(dst/f'f{i}.png')
    overview.extend([np.hstack((v[32:318,210:434],m[32:318,210:434])) for _,v in ps])
 for j in js:
    for label,p in refs[j]:
        v=ref(p)
        t=crown(v);mt=crown(m)
        diff=cv.absdiff(v,m)
        rows.append([i,round((i-198)/30,3),round(i/30,3),j,label,t,mt,span(v,t+60),span(m,mt+60),round(diff[32:301,232:412].mean(),3),round(diff[t:t+80,252:392].mean(),3),round(diff[t+70:t+161,264:380].mean(),3)])
out.stdin.close()
assert out.wait()==0
write('bow.csv',rows)
print('frames,pairs,images,exact alternatives',len(frames),len(rows)-1,len(cache),len(overview))
idx=0
for page in range((len(overview)+11)//12):
 im=Image.new('RGB',(1368,4*320),'#172235')
 pen=ImageDraw.Draw(im)
 for j,(i,label) in enumerate([(i,l)for i in frames if i in refs for l,p in refs[i]][page*12:page*12+12]):
    x=j%3*456;y=j//3*320
    pen.text((x+4,y+2),f'F{i}    {label}　/　モデル    {(i-198)/30:.3f}秒',fill='white',font=font)
    im.paste(Image.fromarray(overview[idx][:,:,::-1]),(x+4,y+32));idx+=1
 im.save(dst/f'poses-{page+1}.png')
assert idx==len(overview)
board([labelled(222)[0],model(222),labelled(235)[0],model(235)]).save(dst/'depth.png')
# Detail at the deepest bow, in the same coordinate system as the full-body comparison.
guide=Image.new('RGB',(1472,450),'#19263c')
d=ImageDraw.Draw(guide)
small=ImageFont.truetype('meiryo.ttc',14)
for col,(title,pic) in enumerate([*labelled(235),model(235)]):
 x=368*col
 d.text((x+4,9),title,fill='#a9eee8' if col==3 else 'white',font=font)
 guide.paste(Image.fromarray(pic[105:300,240:400,::-1]).resize((320,390),0),(x+40,46))
 for y in range(110,300,10):
    yy=46+(y-105)*2+1
    d.text((x+5,yy-10),str(y),fill='#fff1d0',font=small)
    for xx in range(x+40,x+360,10):d.line((xx,yy,xx+1,yy),fill='#cb5575')
guide.save(dst/'guide.png')
prev=dst.parents[3]/'psd-sweep/preview'
with (prev/'frame-audit/bow/bow.csv').open(encoding='utf-8-sig') as f:old=list(csv.reader(f))[1:]
assert len(old)==len(rows)-1
def metrics(r):
 a,b,c,d,*rgb=map(float,r[5:])
 return np.array([abs(a-b),abs(c-d),*rgb])
stats=[['F','動作秒','同時刻','比較数']+[k+t for k in ['頭頂絶対差','幅絶対差','頭部RGB','頭頂RGB','耳顔RGB'] for t in ['前','後']]]
for i in frames:
 pairs=[(a,v) for a,v in zip(old,rows[1:]) if v[0]==i]
 assert all(int(a[0])==i and a[4]==v[4] for a,v in pairs)
 stats.append([i,round((i-198)/30,3),int(i in refs),len(pairs),*np.mean([[metrics(a),metrics(v)]for a,v in pairs],0).T.flatten().round(4)])
write('change.csv',stats)
for group in (1,0,None):
 data=[x[4:] for x in stats[1:] if group==None or x[2]==group]
 print(len(data),np.mean(data,0).round(2))
cap=cv.VideoCapture(str(prev/'psd.mp4'))
sheet=Image.new('RGB',(1344,1860))
for i in range(279):
 assert cap.grab()
 if i in (222,235,248):
    pic=cap.retrieve()[1][80:,:640]
    sheet.paste(board([labelled(i)[0],(f'修正前 F{i}',pic),model(i)]),(0,620*(222,235,248).index(i)))
cap.release()
sheet.resize((1008,1395),Image.Resampling.LANCZOS).save(dst/'before-after.png')
