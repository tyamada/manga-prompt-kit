import csv,numpy as np
from pathlib import Path
p=Path(__file__).parent
def read(n):return list(csv.reader((p/(n+'.csv')).read_text(encoding='utf-8-sig').splitlines()))[1:]
a=read('fingers')
assert len(a)==5670
j=read('segments')
r=read('motion')
t=read('twist')
out=[['F','動作','秒','区分','原画案数','指の目視点数','関節最大移動','関節最大二階差分','指節最大方向変化','上腕最大ひねり変化','前腕最大ひねり変化','最大傾斜変化','次への最大移動']]
x=np.array([w[6:9]for w in r],float).reshape(567,10,3)
h=np.array([w[7:10]for w in j],float).reshape(567,28,3)
pos=np.concatenate([x,h],1)
delta=pos-np.roll(pos,1,axis=0)
vel=np.linalg.norm(delta,axis=-1).max(1)
acc=np.linalg.norm(delta-np.roll(delta,1,axis=0),axis=-1).max(1)
tilt=np.array([w[12]for w in r if w[12]],float).reshape(567,-1)
dt=abs(tilt-np.roll(tilt,1,axis=0)).max(1)
arts=read('art')
for i in range(567):
 q=r[10*i]
 assert np.max(abs(h[i,[1,4,7,10,13,15,18,21,24,27]]-np.array([w[8:11]for w in a[i*10:i*10+10]],float)))<.00002
 out.append(q[:3]+[q[4],sum(w[0]==str(i) for w in arts)//10,sum(bool(w[-2]) for w in a[10*i:10*i+10])]+[round(float(v),5) for v in [vel[i],acc[i],max(float(w[12]) for w in j[i*28:i*28+28]),*[max(abs(float(w[k]))for w in t[i*2:i*2+2])for k in [11,12]],dt[i],vel[(i+1)%567]]])
with (p/'continuity.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(out)
print('art / tips',sum(r[4] for r in out[1:]),sum(r[5] for r in out[1:]))
for b in [read('../digits/fingers'),a]:
 print(np.mean([float(w[-2])for w in b if w[-2]]),[max((float(w[k]),w[0]) for w in b if w[4]=='親指' and int(w[0])<=96)for k in [12,13,14]])
for i in np.where(np.roll([w[1]for w in out[1:]],1)!=np.array([w[1]for w in out[1:]]))[0]:assert vel[i]==0
