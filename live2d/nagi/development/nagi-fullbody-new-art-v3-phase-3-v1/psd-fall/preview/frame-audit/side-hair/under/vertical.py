"""Measure the upper long locks independently of short hair and face occlusion."""
import csv,sys
from pathlib import Path
import numpy as np
def read(folder):
    return np.memmap(Path(folder)/'0.bin',mode='r',dtype='uint8',shape=(97,320,240,12))
old,new=map(read,sys.argv[1:3])
def measure(im,x0,x1):
    strip=im[130:186,x0:x1]
    y,x=np.where(strip[:,:,6]>=128)
    center=np.array([x[y==k].mean() for k in range(56)])+200+x0
    assert np.isfinite(center).all()
    angle=np.degrees(np.arctan(np.polyfit(np.arange(56),center,1)[0]))
    top=im[:,x0:x1]
    cover=((top[:,:,3]==3)&(top[:,:,8:10].max(axis=2)>=128)).sum()
    return [round(angle,3),round(np.ptp(center),3),cover]
rows=[]
for i in range(97):
    for side,left,right in [('L',0,122),('R',122,240)]:
        rows.append([398+i,round((398+i)/30,3),side,*measure(old[i],left,right),*measure(new[i],left,right)])
with Path(__file__).with_name('vertical.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f,lineterminator='\n')
    wr.writerow(['F','秒','画面側']+[p+k for p in ['前','後'] for k in ['鉛直からの角度','中心X範囲','顔耳の前の長い束px']])
    wr.writerows(rows)
v=np.abs(np.array([r[3:] for r in rows],float))
print('mean',v.mean(0),'max',v.max(0),'cover',v[:,[2,5]].sum(0))
for r in rows:
    if r[0] in [398,421,448,468]:print(r)
