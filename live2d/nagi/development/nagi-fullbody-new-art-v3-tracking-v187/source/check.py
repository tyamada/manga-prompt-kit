from pathlib import Path
import numpy as np,cv2 as cv,csv,json,sys
out=Path(__file__).resolve().parents[1]
work=Path(sys.argv[1])
def read(v):
 p=out.parent/out.name.replace('187',str(v))/'preview/face-audit/face.csv'
 if v==186:p=p.parent.parent/'alpha45/face.csv'
 r=list(csv.DictReader(p.open(encoding='utf-8-sig')))
 assert len(r)==97
 return {k:np.array([float(x[k] or 'nan') for x in r]) for k in r[0]}
a,b=map(read,[186,187])
summary={}
for k in ['両目中心X','左虹彩Y','右虹彩Y','鼻X','口X','口Y','顎先X','顎先Y','輪郭76%幅']:
 summary[k]=[round(np.nanmean(abs(d['差'+k])),3) for d in [a,b]]
for side in '左右':
 key='Live2D'+side+'虹彩Y'
 summary[key+'最大変化']=round(np.nanmax(abs(a[key]-b[key])),3)
for kind in ['turn','continuity']:
 im=np.memmap(work/f'compare/{kind}-v187.rgb',dtype='uint8',mode='r',shape=(97 if kind=='turn' else 567,960,640,3))
 if kind!='turn':im=im[398:495]
 counts=[]
 for n,frame in enumerate(im):
  roi=cv.resize(frame[:216,160:480],(640,432),interpolation=cv.INTER_LANCZOS4)
  x=round(b['Live2D鼻X'][n])
  parts=cv.connectedComponentsWithStats((roi[303:322,x-11:x+12,1]<206).astype('uint8'))[2][1:,-1]
  counts.append(int(sum(parts>=3)))
 assert counts==[1]*97,(kind,np.where(np.array(counts)!=1))
 summary[kind+'鼻一本']=sum(counts)
# Check both the isolated motion and the segment of the full sequence.
protected=[*range(63,69),*range(80,85)]
def lowest(im):
 b,g,r=im.astype('int16').transpose(2,0,1)
 m=((g>193)&(r-g>13)&(r>225)&(b<231)).astype('uint8')
 m[:297]=0;m[387:]=0
 m=cv.morphologyEx(m,cv.MORPH_OPEN,np.ones((5,5),np.uint8))
 _,lab,stats,_=cv.connectedComponentsWithStats(m)
 m=lab==1+np.argmax(stats[1:,cv.CC_STAT_AREA])
 y=431-np.argmax(m[::-1],axis=0);y[~m.any(0)]=0
 y=np.median(np.stack([np.roll(y,j) for j in range(-2,3)]),axis=0)
 return np.median(np.where(y>=y.max()-1)),y.max()
for kind in ['turn','continuity']:
 def rgb(folder,v):
  raw=np.memmap(folder/f'compare/{kind}-v{v}.rgb',dtype='uint8',mode='r',shape=(97 if kind=='turn' else 567,960,640,3))
  return raw if kind=='turn' else raw[398:495]
 before=rgb(Path(sys.argv[2]),186)
 after=rgb(work,187)
 differences=[];iy=[]
 for n in range(97):
  pair=[cv.resize(seq[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4) for seq in (before,after)]
  if n in protected:
   differences.append(np.subtract(*map(lowest,pair)).tolist())
  for k in ['Live2D左虹彩X','Live2D右虹彩X']:
   if np.isnan(a[k][n]):continue
   u=round(a[k][n])
   centers=[]
   for im in pair:
    blue,g,r=im[268:287,u-12:u+13].astype(float).transpose(2,0,1)
    mask=(blue-g>19)&(blue-r>12)&(g>83)&(g<215)
    if mask.sum()>15:centers.append(np.where(mask)[0].mean())
   if len(centers)==2:iy.append(abs(centers[0]-centers[1]))
 summary[kind+'顎先最大変化']=np.abs(differences).max()
 summary[kind+'虹彩色領域の高さ最大変化']=round(max(iy),3)
 summary[kind+'虹彩測定数']=len(iy)
assert summary['turn顎先最大変化']==summary['continuity顎先最大変化']==0
print({k:v for k,v in summary.items() if '変化' in k or '数' in k})
(out/'preview/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
