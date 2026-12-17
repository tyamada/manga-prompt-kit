import csv,sys
import numpy as np
import cv2
from pathlib import Path
out=Path(__file__).resolve().parents[1]
art=out.parent/'nagi-fullbody-new-art-v3-turn-midpoints-v1/art'
base,work=map(Path,sys.argv[1:])
def frames(folder,version,kind):
    n=97 if kind=='turn' else 567
    a=np.memmap(folder/'compare'/f'{kind}-v{version}.rgb',dtype='uint8',mode='r',shape=(n,960,640,3))
    return a if n==97 else a[398:495]
a,b=[frames(work,v,'turn') for v in (175,176)]
c,d=[frames(path,v,'continuity') for path,v in [(base,175),(work,176)]]
assert np.array_equal(a,frames(base,175,'turn'))
rows=[]
for f in sorted(art.glob('turn-*.png')):
    n=round(int(f.stem[5:])*.03)
    im=cv2.imread(str(f),cv2.IMREAD_UNCHANGED)
    ref=cv2.resize(im,(320,384),interpolation=cv2.INTER_AREA)
    target=ref[:,:,2::-1].astype(np.int16)
    row=[n,f'{n/30:.3f}',f.name]
    for orig,edited in [(a,b),(c,d)]:
        x,y=[img[n,:384,160:480].astype(np.int16) for img in (orig,edited)]
        changed=np.any(x!=y,axis=2)&(ref[:,:,3]>230)
        errors=[round(float(np.abs(img[changed]-target[changed]).mean()),3) for img in (x,y)]
        assert changed.sum()>5000 and errors[1]<errors[0],(n,errors)
        row.extend([changed.sum(),*errors])
    rows.append(row)
assert len(rows)==29
with (out/'preview/art-check.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['F','秒','原画','単体照合画素','単体v175','単体v176','通し照合画素','通しv175','通しv176'])
    w.writerows(rows)
print('Mean of 29 frame RGB errors',np.mean([[r[i] for i in (4,5,7,8)] for r in rows],axis=0))
expression=np.any(a!=c,axis=3)
assert expression.any()
assert np.array_equal(a[expression],b[expression])
assert np.array_equal(c[expression],d[expression])
print('Unchanged expression pixels',expression.sum())
