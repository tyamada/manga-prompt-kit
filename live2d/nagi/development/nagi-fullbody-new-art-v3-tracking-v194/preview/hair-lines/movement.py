from pathlib import Path
import csv,numpy as np
p=Path(__file__).resolve().parent
def read(path):
 with path.open(encoding='utf-8-sig') as f:
  rows=csv.reader(f);head=next(rows)
  return head,list(rows)
a,r=read(p.parent/'hair-audit/frames.csv')
h,t=read(p/'highlights.csv')
keys=np.array([i for i,x in enumerate(t) if '/' not in x[2] and i!=96])
assert len(keys)==34
with (p/'movement.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['項目','原画時刻数','原画幅','同時刻動画幅','全動画幅','前コマ移動絶対値中央値','最大移動F','最大移動符号付','対応原画との差絶対値平均'])
 for rows,start,size,header in [(r,5,50,a),(t,3,8,h)]:
  for k in range(start,start+size):
   x,y=np.array([[float(row[j] or 'nan') for row in rows] for j in (k,k+size)])
   m=keys[np.isfinite(x[keys]+y[keys])]
   d=np.diff(x);j=np.nanargmax(abs(d))
   w.writerow([header[k][2:],len(m),*np.round([np.ptp(y[m]),np.ptp(x[m]),np.nanmax(x)-np.nanmin(x),np.nanmedian(abs(d)),j+1,d[j],np.mean(abs(x[m]-y[m]))],3)])
