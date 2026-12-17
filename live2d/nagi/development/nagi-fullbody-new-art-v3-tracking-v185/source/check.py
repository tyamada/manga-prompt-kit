from pathlib import Path
import numpy as np,cv2 as cv,csv,json,sys
out=Path(__file__).resolve().parents[1]
work=Path(sys.argv[1])
def read(v):
 p=out.parent/out.name.replace('185',str(v))/'preview/face-audit/face.csv'
 r=list(csv.DictReader(p.open(encoding='utf-8-sig')))
 assert len(r)==97
 return {k:np.array([float(x[k] or 'nan') for x in r]) for k in r[0]}
a,b=map(read,[184,185])
summary={}
for k in ['両目中心X','左虹彩Y','右虹彩Y','鼻X','口X','口Y','顎先X','顎先Y','輪郭76%幅']:
 summary[k]=[round(np.nanmean(abs(d['差'+k])),3) for d in [a,b]]
for side in '左右':
 key='Live2D'+side+'虹彩Y'
 summary[key+'最大変化']=round(np.nanmax(abs(a[key]-b[key])),3)
for kind in ['turn','continuity']:
 im=np.memmap(work/f'compare/{kind}-v185.rgb',dtype='uint8',mode='r',shape=(97 if kind=='turn' else 567,960,640,3))
 if kind!='turn':im=im[398:495]
 counts=[]
 for n,frame in enumerate(im):
  roi=cv.resize(frame[:216,160:480],(640,432),interpolation=cv.INTER_LANCZOS4)
  x=round(b['Live2D鼻X'][n])
  parts=cv.connectedComponentsWithStats((roi[303:322,x-11:x+12,1]<206).astype('uint8'))[2][1:,-1]
  counts.append(int(sum(parts>=3)))
 assert counts==[1]*97,(kind,np.where(np.array(counts)!=1))
 summary[kind+'鼻一本']=sum(counts)
print(summary)
(out/'preview/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
