from pathlib import Path
import csv,cv2 as cv,numpy as np
out=Path(__file__).resolve().parent
src=(out/'audit.py').read_text(encoding='utf-8-sig')
exec(src[:src.index('cap=cv.VideoCapture')])
locks=list(csv.DictReader((out.parent/'alpha45-review/hair.csv').open(encoding='utf-8-sig')))
rows=[]
for n,rr in refs.items():
 for ref in rr:
  for i,r in enumerate(locks[6*n:6*n+6]):
   y=[460,570,640][i%3]
   b,g,red=ref['im'][y-1:y+2].mean(0).T
   l,h=(200,295) if i<3 else (350,450)
   xs=np.flatnonzero((g<145)&(red>g-25)&(np.arange(640)>=l)&(np.arange(640)<h))
   bands=[a for a in np.split(xs,np.where(np.diff(xs)>1)[0]+1) if len(a)>5]
   if not bands:continue
   target=[246,234,244,403,416,407][i]
   seg=max(bands,key=lambda a:len(a)-abs(a.mean()-target)*.65)
   u=(int(seg[0])+int(seg[-1]))/2
   if abs(u-target)>26 or len(seg)>52:continue
   rows.append([n,ref['label'],r['側'],r['高さ'],u,r['v189 X'],float(r['v189 X'])-u])
with (out/'locks.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 writer=csv.writer(fp,lineterminator='\n')
 writer.writerow(['F','原画','側','高さ','原画X','v189 X','差X'])
 writer.writerows(rows)
for key in ['襟元','胸元','毛先付近']:
 subset=[r for r in rows if r[3]==key and '112' not in r[1]]
 print(key,len(subset),np.mean([abs(r[-1]) for r in subset]),sorted(subset,key=lambda r:abs(r[-1]))[-3:])
