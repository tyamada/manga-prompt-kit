"""Verify the lower end against the solo view without tracing through eyebrows."""
import csv,sys,cv2 as cv,numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((out/'fringe.csv').open(encoding='utf-8-sig')))
from hair import mask,bands
def tip(frame,x):
 m=mask(frame)
 l=h=x
 yy=265
 for j in range(265,295):
  segs=[(a,b) for a,b in bands(m[j]) if a<=h+2 and b>=l-2 and b-a<36]
  if not segs:
   if j-yy>2:break
   continue
  l,h=min(segs,key=lambda z:abs(sum(z)-l-h))
  yy=j
 return (l+h)/2,yy
table=[]
for version,w in zip(['v194','v195'],sys.argv[1:]):
 def read(k,n):
  return np.memmap(Path(w)/('compare/'+k+'-'+version+'.rgb'),'uint8','r',shape=(n,960,640,3))
 a,b=read('turn',97),read('continuity',567)[398:495]
 for n,(f,g) in enumerate(zip(a,b)):
  def crop(frame):
   return cv.resize(frame[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
  x,y=[float(rows[n][version+'前髪先'+k]) for k in 'XY']
  i,j=round(x),int(y)
  table.append([version,n,x,y,*tip(crop(f),x),*tip(crop(g),x)])
 a=np.array(table[-97:])[:,2:].astype(float)
 print(version,np.ptp(a,axis=0),'discrepancies',np.where(np.abs(a[:,2:4]-a[:,4:]).max(axis=1)>2)[0])
with (out/'lower-tip.csv').open('w',encoding='utf-8-sig',newline='') as f:
 c=csv.writer(f,lineterminator='\n')
 c.writerow(['版','F','単体X','単体Y','下部単体X','下部単体Y','下部通しX','下部通しY'])
 c.writerows(table)
