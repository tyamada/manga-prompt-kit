"""Measure the full motion before video compression at review scale."""
from pathlib import Path
import csv,sys
import cv2 as cv,numpy as np
from hair import features,labels
out=Path(__file__).resolve().parents[1]
cv.setNumThreads(2)
rows=[]
for kind in ('turn','continuity'):
 def render(w,v):
  a=np.memmap(w/f'compare/{kind}-v{v}.rgb','uint8','r',shape=(97 if kind=='turn' else 567,960,640,3))
  if kind=='continuity':a=a[398:495]
  def measure(n,frame):
   roi=cv.resize(frame[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
   vals=features(roi,n)[0]
   return [vals[labels.index(k)] for k in ('頭頂Y','前髪先X','前髪先Y')]
  return np.array([measure(n,f) for n,f in enumerate(a)])
 a,b=[render(Path(w),v) for v,w in enumerate(sys.argv[1:],194)]
 print(kind,'ranges',np.ptp(a,axis=0),np.ptp(b,axis=0),'max delta',abs(a-b).max(axis=0))
 assert np.array_equal(a[:,0],b[:,0])
 for i in range(97):rows.append([kind,i,round(i/30,3),*a[i],*b[i],*(b[i]-a[i])])
with (out/'fringe.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['映像','F','秒']+[v+k for v in ['v194','v195','差'] for k in ['頭頂Y','前髪先X','前髪先Y']])
 w.writerows(rows)
