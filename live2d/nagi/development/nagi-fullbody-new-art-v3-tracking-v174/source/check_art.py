"""Check each target frame against its reference in fixed Core render coordinates."""
from pathlib import Path
import csv,sys
import numpy as np
import cv2
out=Path(__file__).resolve().parents[1]
art=out.parent/'nagi-fullbody-new-art-v3-shift-midpoints-v1/art'
base,work=map(Path,sys.argv[1:])
def sequence(d,v):
    return np.memmap(d/'compare'/f'continuity-v{v}.rgb',mode='r',dtype=np.uint8,shape=(567,960,640,3))
before,after=sequence(base,173),sequence(work,174)
rows=[]
for file in sorted(art.glob('shift-*.png')):
    n=round(int(file.stem.split('-')[1])*30/1000)
    a,b=[x[n+287].astype(np.int16) for x in (before,after)]
    ref=cv2.imread(str(file),cv2.IMREAD_UNCHANGED)
    assert ref.shape==(1536,1024,4)
    y,x=np.indices(a.shape[:2])
    ref=ref[((y+.5)*1.6).astype(int),((x+.5)*1.6).astype(int)]
    changed=np.any(a!=b,axis=2)
    area=(ref[:,:,3]>220)&(y>=246)&(y<565)&(x>=176)&(x<464)
    mask=changed&area
    assert mask.any()
    target=ref[:,:,:3][:,:,::-1].astype(np.int16)
    errors=[round(float(np.abs(img[mask]-target[mask]).mean()),3) for img in (a,b)]
    rows.append([n,f'{n/30:.3f}',file.name,int(changed.sum()),int(mask.sum()),*errors])
assert len(rows)==28
with (out/'preview/art-check.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['F','秒','参照原画','変更画素数','比較画素数','v173 RGB平均絶対差','v174 RGB平均絶対差'])
    writer.writerows(rows)
print(len(rows),sum(r[-1]<r[-2] for r in rows),min(r[3] for r in rows),max(r[3] for r in rows))
