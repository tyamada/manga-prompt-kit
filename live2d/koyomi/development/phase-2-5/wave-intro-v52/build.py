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
from PIL import Image
root=Path(__file__).resolve().parent
keys=['ParamRigShoulderR','ParamRigElbowR','ParamRigWristR','ParamRigWaveDepth','ParamRigWaveElbowReachR']
times=[.29,.69,1.315,1.915]
def pose(c,t):return {k:f(t) for k,f in c.items()}
def draw(p):return m.draw(p,(340,680),(382,548),512)
import shutil,uuid
def fit(t,art,box,wrist):
    # Visible skin centroid in the registered right-hand region.
    x,y,r,b=box
    a=np.asarray(Image.open(art).crop(box)).astype(float)
    mask=(a[:,:,3]>128)&(a[:,:,1]>130)&(a[:,:,0]-a[:,:,1]<86)&(a[:,:,0]>195)
    target=np.array(np.where(mask)[::-1]).mean(1)+[x,y]
    p=pose(w,t)
    g=m.update(p)
    hand=next(n for j,n in enumerate(m.names) if n.startswith('HandR') and m.opac[j]>.99)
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
    if t==.29: lo[0]=-10; lo[1]=45; lo[2]=0; hi[4]=.04
    if t==1.315: hi[4]=.08; hi[3]=1.81; lo[0]=1; hi[1]=135; hi[2]=-4
    def cost(v):
        delta=measure(p|dict(zip(keys,v)))-goal
        return np.r_[delta*[1,1,.45,.45],(v-old)/scale*9]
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
    print(t,goal.round(1),initial.round(1),measure(p|dict(zip(keys,v))).round(1),(v-old).round(3),flush=True)
    return v-old
arts=sorted((root.parent/'wave-midpoints-v1').glob('wave-*.png'))
boxes=[(260,580,394,681),(296,257,429,398),(297,414,440,552),(269,742,339,879)]
wrists=[(324,644),(355,410),(356,549),(324,721)]
deltas=[fit(*z) for z in zip(times,arts,boxes,wrists,strict=True)]
limits=[(-30,82),(0,150),(-30,30),(0,2),(0,1)]
def offset(t,i):
    anchors=[.15,.43,.95,1.68,2.15]
    for a,b,mid,delta in zip(anchors,anchors[1:],times,deltas):
        if a<t<b:
            u=(t-a)/(mid-a) if t<mid else (b-t)/(b-mid)
            if mid==.29 and t>mid:u=min(1,(b-t)/.091)
            if mid==.29 and i==1 and .29<t<.40:
                return delta[i]*u*u*(3-2*u)-1.4*np.sin(2*np.pi*(t-.29)/.11-np.pi)*np.sin(np.pi*(t-.29)/.11)**2
            return delta[i]*u*u*(3-2*u)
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
        extra={clock(t) for t in [*times,.15,.43,.95,1.68,2.15,*[j/120 for j in range(19,258)]]}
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
old='koyomi-point-intro-v51'
new='koyomi-wave-intro-v52'
if not dst.exists():
    shutil.copytree(src,dst)
    for path in dst.glob(old+'.*'):
        dest=path.with_name(path.name.replace(old,new))
        path.rename(dest)
        if dest.suffix=='.json':
            data=json.loads(dest.read_text().replace(old,new).replace('自己紹介 v51','自己紹介 v52'))
            if '.vtube.' in dest.name:
                data['ModelID']=uuid.uuid5(uuid.NAMESPACE_URL,new).hex
                for h in data['Hotkeys']:h['HotkeyID']=uuid.uuid5(uuid.NAMESPACE_URL,new+'/'+h['Name']).hex
            dest.write_text(json.dumps(data,ensure_ascii=False)+'\n')
else:
    raise FileExistsError(dst)
for name in ('wave','introduction'):
    path=dst/'motions'/(name+'.motion3.json')
    path.write_text(json.dumps(modify(name),ensure_ascii=False)+'\n')
