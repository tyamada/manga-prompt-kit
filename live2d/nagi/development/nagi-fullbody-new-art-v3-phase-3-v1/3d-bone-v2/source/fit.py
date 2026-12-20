"""Fit sleeve width gradients on the same designated reference poses as the report."""
from render import *
import json,csv
out=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(out/'preview/frame-audit/arms'))
import compare as c
import cv2 as cv
cv.setNumThreads(2)
base=out.parent/'3d-bone-v1/preview/frame-audit/arms'
def rows(f):
 with (base/f).open(encoding='utf-8-sig') as file:return list(csv.reader(file))[1:]
def track(f):
 m=json.loads(f.read_text('utf8'))
 return {v['Id'][5:]:v['Segments'][1::3] for v in m['Curves']}
t=track(out/'runtime/motions/Sequence.motion3.json')
x=np.array(list(t.values())).T
active={}
for r in rows('depth.csv'):
 if r[3]=='指定' and r[11] and abs(float(r[9]))>=30:
    active.setdefault(int(r[0]),set()).add(('左右'.index(r[6]),['上腕','前腕'].index(r[7])))
refs={}
for r in rows('both.csv'):
 if r[3]=='指定' and r[8]:
    refs.setdefault((int(r[0]),'左右'.index(r[6]),['上腕','前腕'].index(r[7])),[]).append(np.array(r[8:12],float))
def control(s,j):return ['Upper','Lower'][j]+'Taper'+'RL'[s]
values=[0,-.48,.48,-.85,.85]
cap=cv.VideoCapture(str(out.parent/'psd-focus/preview/psd.mp4'))
samples=[]
for i in range(max(active)+1):
 assert cap.grab()
 if i not in active:continue
 gray=cv.cvtColor(cap.retrieve()[1][80:,:640],cv.COLOR_BGR2GRAY)
 for value in values:
    row=x[i].copy()
    for s,j in active[i]:row[list(t).index(control(s,j))]=value
    samples.append((i,value,row,gray))
cost={}
for k in range(0,len(samples),60):
 batch=samples[k:k+60]
 for pic,(i,val,row,c.oldgray) in zip(render(list(t),[r[2] for r in batch]),batch):
    im=pic[:,:,::-1].copy()
    c.newgray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    for s in set(s for s,j in active[i]):
        m=c.measure(i,im,1,s,0)
        for j in range(2):
            if (s,j) not in active[i]:continue
            got=np.array(c.widths(m[j]))
            diff=got-np.mean(refs[i,s,j],0)
            err=abs(diff[2]-diff[0])+1.5*abs(diff[3])+.45*sum(abs(diff[:3]))+1.6*abs(val)
            cost.setdefault((s,j),{}).setdefault(i,[]).append(err)
# Dynamic programming with a quadratic change cost and neutral ends.
result={}
v=np.array(values)
for (s,j),poses in cost.items():
 result[control(s,j)]=a=np.zeros(567)
 for chunk in np.split(np.array(sorted(poses)),np.flatnonzero(np.diff(sorted(poses))>7)+1):
    dp=4*v*v
    back=[]
    for i in chunk:
        edge=dp[:,None]+6*(v[None,:]-v[:,None])**2
        back.append(edge.argmin(0))
        dp=edge.min(0)+poses[i]
    best=(dp+4*v*v).argmin()
    for i,prev in zip(chunk[::-1],back[::-1]):
        a[i]=v[best];best=prev[best]
    knots=np.r_[chunk[0]-4,chunk,chunk[-1]+4]
    region=np.arange(knots[0],knots[-1]+1)
    a[region]=np.interp(region,knots,a[knots])
 result[control(s,j)]=np.convolve(a,[.12,.76,.12],'same')
 print(control(s,j),len(poses),a.min(),a.max())
with Path(__file__).with_name('taper.csv').open('w',newline='') as file:
 writer=csv.writer(file,lineterminator='\n')
 writer.writerow(result)
 writer.writerows(np.array(list(result.values())).T.round(6))
