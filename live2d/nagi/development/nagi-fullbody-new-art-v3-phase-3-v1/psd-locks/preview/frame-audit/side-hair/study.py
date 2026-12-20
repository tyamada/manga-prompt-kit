from pathlib import Path
import csv,sys,collections,math
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
out=dst.parent
dev=out.parents[3]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,target,art
def norm(p):
 if p==idle:
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,4),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
cap=cv.VideoCapture(str(out.parent/'psd.mp4'))
frames={}
for i in range(495):
 assert cap.grab()
 if i>=398:frames[i]=cap.retrieve()[1][80:,:640]
cap.release()
def runs(im,y,side,short=False):
 a,b=[(250,304),(343,394)][side] if not short else [(278,325),(318,365)][side]
 z=np.flatnonzero(im[y,a:b,2]<122)+a
 return [(int(p[0]),int(p[-1])) for p in np.split(z,np.where(np.diff(z)>1)[0]+1) if len(p)>=2]

def band(im,y,side,anchor,short=False):
 rows=[]
 for h in range(y-1,y+2):
    rr=runs(im,h,side,short)
    # At chest height a single bright seam can split the same bundle.
    if not short and y==300 and len(rr)>1:
        fused=[]
        for l,r in rr:
            if fused and l-fused[-1][1]==2:fused[-1]=(fused[-1][0],r)
            else:fused.append((l,r))
        rr=fused
    if rr:
        l,r=min(rr,key=lambda ab:abs(sum(ab)/2-anchor))
        if abs((l+r)/2-anchor)<13 and r-l<27:rows.append((l,r))
 if len(rows)<2:return None
 l,r=np.median(rows,axis=0)
 return (float(l+r)/2,float(r-l+1),float(l),float(r))
def save(name,rows):
 with (dst/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
ys=[235,270,300,320,335]
def track(im,side):
 return [band(im,y,side,x)for y,x in zip(ys,[[281,277,274,273,276],[363,369,372,373,369]][side])]
def angle(p,q,h):return round(math.degrees(math.atan2(q[0]-p[0],h)),2) if p and q else ''
def params(t):
 return [v for p in t for v in (p[:2] if p else ('',''))]+[angle(t[0],t[2],65),angle(t[2],t[4],35)]
cache={}
def source(p):
 if p not in cache:cache[p]=norm(p)
 return cache[p]
data=[['F','通し秒','原画F','原画','画面側']+[f'{k}{f}'for k in ['原画','動画'] for f in [*[f'{v}{y}' for y in ys for v in ['中心X','幅']], '上部角','下部角']]+['短い横髪周辺RGB差','長い横髪周辺RGB差']]
for i,im in frames.items():
 for j in target(i)[1]:
    for label,p in refs[j]:
        a=source(p)
        for side in range(2):
            x=246 if not side else 327
            u=260 if not side else 350
            data.append([i,'%.3f'%(i/30),j,label,'左右'[side],*params(track(a,side)),*params(track(im,side)),*[round(cv.absdiff(a[z],im[z]).mean(),3)for z in (np.s_[137:196,x:x+70],np.s_[210:354,u:u+37])]])
save('long.csv',data)
print(len(data)-1,len(cache),sum('' in row for row in data[1:]))
short=[['F','画面側','画像','中心X145','幅145','中心X160','幅160','角度']]
for i,side,anchor in [(421,1,340),(468,0,302)]:
 for name,im in [('原画',source(refs[i][0][1])),('動画',frames[i])]:
    p,q=[band(im,y,side,anchor,True) for y in [145,160]]
    short.append([i,'左右'[side],name,*p[:2],*q[:2],angle(p,q,15)])
save('short.csv',short)


for side in '左右':
 arr=np.array([np.subtract(row[17:29],row[5:17]) for row in data[1:] if row[4]==side and row[0]==row[2]])
 print(side,len(arr),np.abs(arr).mean(0).round(2),np.abs(arr).max(0))
 print([(row[0],row[3],row[5:15])for row in data[1:]if row[4]==side and row[0]==row[2]and max(abs(np.subtract(row[17:27:2],row[5:15:2])))>5])
def sheet(name,ids,box,scale,kind):
 x,y,r,t=box
 w,h=(r-x)*scale,(t-y)*scale
 cols=3 if kind else 2
 canvas=Image.new('RGB',(cols*(w+4),len(ids)*(h+32)),'#182132')
 d=ImageDraw.Draw(canvas)
 font=ImageFont.truetype('meiryo.ttc',16)
 for n,(i,k) in enumerate(ids):
    a=source(refs[i][k][1]);v=frames[i]
    for c,img in enumerate([a,v,v][:cols]):
        left=c*(w+4);top=n*(h+32)
        tile=Image.fromarray(img[y:t,x:r,::-1]).resize((w,h),Image.Resampling.NEAREST)
        if c==2:tile=tile.point(lambda p:int(.55*p))
        canvas.paste(tile,(left,top+29))
        text=[refs[i][k][0]+' 原画','動作補間版','橙 原画　水色 動画'][c]
        d.text((left+5,top+3),f'{i/30:.3f}秒   {text}',font=font,fill='#baf4ef' if c==1 else 'white')
        if c!=2:continue
        for im,color in [(a,'#ff993e'),(v,'#5efbff')]:
            for side in range(2):
                if kind=='short':
                    if side!=int(i==421):continue
                    ps=[band(im,z,side,340 if side else 302,True) for z in (145,160)]
                    levels=[145,160]
                else:ps=track(im,side);levels=ys
                for q in (2,3):
                    line=[(left+(p[q]-x+.5)*scale,top+29+(z-y+.5)*scale)for p,z in zip(ps,levels)]
                    d.line(line,fill=color,width=2)
                    for u,b in line:d.ellipse((u-3,b-3,u+3,b+3),fill=color)
 canvas.save(dst/name)
sheet('short.png',[(421,0),(468,0)],(239,111,406,209),4,'short')
sheet('long.png',[(421,0),(468,0)],(237,188,410,367),3,'long')
items=[(i,k)for i in sorted(frames) if i in refs for k in range(len(refs[i]))]
for j in range(0,len(items),6):
 sheet('poses-%d.png'%(j//6+1),items[j:j+6],(215,89,432,365),2,None)

def ribbon(im):
 b,g,r=im[240:295,292:353].astype(int).transpose(2,0,1)
 return round(np.where((g-r>23)&(b>r))[1].mean()+292,1)
def tip(im,side):
 p=track(im,side)[-1][0]
 for y in range(336,363):
    rr=[(l+h)/2 for l,h in runs(im,y,side) if abs((l+h)/2-p)<4 and h-l<=12]
    if not rr:return (p,y-1)
    p=min(rr,key=lambda x:abs(p-x))
 return (p,362)
tips=[['F','原画','画像','リボン中心X','左先X','左先Y','右先X','右先Y']]
for i,k in items:
 for nm,im in [('原画',source(refs[i][k][1])),('動画',frames[i])]:
    tips.append([i,refs[i][k][0],nm,ribbon(im),*tip(im,0),*tip(im,1)])
save('tips.csv',tips)
sheet('cross.png',[(445,0),(448,0),(454,0)],(234,188,410,367),2,'long')
