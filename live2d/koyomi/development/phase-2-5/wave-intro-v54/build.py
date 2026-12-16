import sys,json
from pathlib import Path
import numpy as np
src,out,adapter=map(Path,sys.argv[1:])
sys.path.insert(0,str(adapter.parent))
import check_core as core
m=core.Model(src)
def curves(name):
 return {c['Id']:core.curve(c['Segments']) for c in json.loads((src/'motions'/(name+'.motion3.json')).read_text())['Curves']}
w=curves('wave')
from targets import anchors, times, arts, boxes, wrists, centroid
keys=['ParamRigShoulderR','ParamRigElbowR','ParamRigWristR','ParamRigWaveDepth','ParamRigWaveElbowReachR']
def pose(c,t):return {k:f(t) for k,f in c.items()}
def draw(p):return m.draw(p,(340,680),(382,548),512)
import shutil,uuid
def fit(t,art,box,wrist):
    target=centroid(art,box)
    p=pose(w,t)
    g=m.update(p)
    hand=next(n for j,n in enumerate(m.names) if n.startswith(('HandR','WaveReturnArt')) and m.opac[j]>.99)
    def pts(g,k):return g[k]*[512,-512]+[512,768]
    def measure(q):
        g=m.update(q)
        return np.r_[pts(g,hand).mean(0),pts(g,'CuffR').mean(0)]
    initial=measure(p)
    old=np.array([p[k] for k in keys])
    lo=np.array([-30,0,-30,0,0])
    hi=np.array([82,150,30,2,1.])
    scale=np.array([12,24,22,.65,.5])
    goal=np.r_[target,wrist]
    # Restrict corrections near elbow and wrist limits to keep the cuff attached.
    radius=np.array([6,10,15,.23,.09])

    lo=np.maximum(lo,old-radius)
    hi=np.minimum(hi,old+radius)
    def cost(v):
        delta=measure(p|dict(zip(keys,v)))-goal
        return np.r_[delta*[1,1,.45,.45],(v-old)/scale*19]
    v=np.clip(old,lo,hi)
    for _ in range(12):
        base=cost(v)
        J=np.stack([(cost(v+d)-base)/.005 for d in np.diag(scale*.005)],1)
        active=list(range(5))
        while active:
            step=np.zeros(5)
            step[active]=np.linalg.lstsq(J[:,active],-base,rcond=None)[0]*scale[active]
            bad=[i for i in active if (v[i]<=lo[i] and step[i]<0) or (v[i]>=hi[i] and step[i]>0)]
            if not bad:break
            active=[i for i in active if i not in bad]
        if not active:break
        best=min([np.clip(v+step*s,lo,hi) for s in (0,.125,.25,.5,1)],key=lambda z:np.linalg.norm(cost(z)))
        if np.linalg.norm(best-v)<.0001:break
        v=best
    idx=times.index(t)
    # Limit additional travel over short intervals to avoid abrupt reversals.
    travel=np.linalg.norm((measure(p|dict(zip(keys,v)))-initial)[:2])
    amount=min(strength[idx],caps[idx]/max(.001,travel))
    return (v-old)*amount

strength=[.55,.65,.6,.65,.8,.7,.72,.7,.8,.8,.75,.8,.65,.7,.65,.6]
caps=[12,12,8,12,16,14,15,12,22,24,20,20,14,14,9,7]
deltas=[fit(*z) for z in zip(times,arts,boxes,wrists,strict=True)]
limits=[(-30,82),(0,150),(-30,30),(0,2),(0,1)]
def offset(t,i):
    for a,b,mid,delta in zip(anchors,anchors[1:],times,deltas):
        if a+.0002<t<b-.0002:
            if mid==1.40625: b=1.45
            if mid==1.04125: a=.985
            if mid==1.22375: b=1.30
            if not a<t<b: return 0
            u=(t-a)/(mid-a) if t<mid else (b-t)/(b-mid)
            # Distribute the upward motion before the fast palm rotation.
            advance=0
            if mid==.325 and i==1:
                advance=2.65*min(1,max(0,(t-.31)/.023))
                if t<.3334: advance+=2.45*min(1,(.3334-t)/.024)
            return (delta[i]+advance)*u*u*(3-2*u)
    return 0

def modify(name):
    doc=json.loads((src/'motions'/(name+'.motion3.json')).read_text())
    intro=name=='introduction'
    def local(t):return (t-.18)*2.46/2.55 if intro else t
    def clock(t):return round(.18+t*2.55/2.46,8) if intro else t
    for c in doc['Curves']:
        if c['Id'] not in keys:continue
        i=keys.index(c['Id'])
        s=c['Segments']
        assert set(s[2::3])=={0}
        f=core.curve(s)
        old=dict(zip(s[3::3],s[4::3]))
        extra={clock(t) for t in [*times,*anchors,*[a+d for a in anchors for d in (-.00015,.00015) if .15<a+d<2.15],*[j/240 for j in range(37,516)]]}
        for t in extra:
            if all(abs(t-k)>1e-6 for k in old):old[t]=f(t)
        count=len(old)-(len(s)-2)//3
        for field in ('TotalPointCount','TotalSegmentCount'):doc['Meta'][field]+=count
        seq=s[:2]
        for t,v in sorted(old.items()):
            d=offset(local(t),i)
            seq.extend([0,t,round(float(np.clip(v+d,*limits[i])),7) if abs(d)>1e-8 else v])
        c['Segments']=seq
    return doc

dst=out/'実行モデル'
old='koyomi-wave-intro-v53'
new='koyomi-wave-intro-v54'
if not dst.exists():
    shutil.copytree(src,dst)
    for path in dst.glob(old+'.*'):
        dest=path.with_name(path.name.replace(old,new))
        path.rename(dest)
        if dest.suffix=='.json':
            data=json.loads(dest.read_text().replace(old,new).replace('自己紹介 v53','自己紹介 v54'))
            if '.vtube.' in dest.name:
                data['ModelID']=uuid.uuid5(uuid.NAMESPACE_URL,new).hex
                for h in data['Hotkeys']:h['HotkeyID']=uuid.uuid5(uuid.NAMESPACE_URL,new+'/'+h['Name']).hex
            dest.write_text(json.dumps(data,ensure_ascii=False)+'\n')
else:
    raise FileExistsError(dst)
for name in ('wave','introduction'):
    path=dst/'motions'/(name+'.motion3.json')
    path.write_text(json.dumps(modify(name),ensure_ascii=False)+'\n')
