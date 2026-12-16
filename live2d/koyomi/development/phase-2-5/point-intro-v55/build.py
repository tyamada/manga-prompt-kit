import sys,json,csv,shutil,uuid
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

src,out,adapter=map(Path,sys.argv[1:4])
sys.path.insert(0,str(adapter.parent))
import check_core as core
root=Path(__file__).resolve().parent
art=root.parent/'point-midpoints-v1'
rows=list(csv.DictReader((art/'timeline.csv').open()))
ref=[r for r in rows if r['kind']=='source']
frames=[int(r['video_frame']) for r in ref]
seconds=[0,.15,.45,.92,1.68,2.15,2.46]
def motion(base,name):
    doc=json.loads((base/'motions'/(name+'.motion3.json')).read_text())
    return {z['Id']:core.curve(z['Segments']) for z in doc['Curves']}
def pose(c,t):return {k:f(t) for k,f in c.items()}
def skin(a):
    r,g,b,alpha=a.astype(np.int16).transpose(2,0,1)
    mask=(alpha>140)&(r>201)&(g>147)&(r-g<78)&(r-b>18)&(b<232)
    n,labels,st,pts=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    i=1+st[1:,4].argmax()
    return pts[i],st[i],labels==i

def target(r):
    a=np.asarray(Image.open(art/r['file']))[215:905,200:468].copy()
    a[:96,235:]=0
    pt,st,_=skin(a)
    return pt+[200,215],st
def cell(m,c,t):
    g=m.update(pose(c,t))
    ids=[j for j,n in enumerate(m.names) if n.startswith(('PointArmArt','KoyomiPointRise','HandR')) and m.opac[j]>.5]
    assert len(ids)==1,(t,ids)
    j=ids[0]
    tex,uv,_=m.meshes[j]
    xy=g[m.names[j]]*[512,-512]+[512,768]
    x,y=np.rint(uv.min(0)+.5).astype(int)
    w,h=np.rint(np.ptp(uv,axis=0)).astype(int)
    a=tex[y:y+h,x:x+w]
    pt,st,mask=skin(a)
    return j,pt+xy.min(0),st,(x,y,w,h),mask
clocks={'point':seconds,'introduction':[2.73,2.73+.15*2.6/2.46,2.73+.45*2.6/2.46,2.73+.92*2.6/2.46,4.53333333,4.95,5.2]}
def timeline(name):
    return np.interp([int(r['video_frame']) for r in rows],frames,clocks[name])

def bake(tile,mask,shift,origin):
    # Inverse skinning. Move the hand and cuff together and pin the shoulder seam.
    h,w=mask.shape
    y,x=np.indices((h,w),dtype=np.float32)
    dist=cv2.distanceTransform((~mask).astype('uint8'),cv2.DIST_L2,5)
    fall=np.clip((dist-12)/125,0,1)
    weight=(1-fall**2*(3-2*fall)).astype(np.float32)
    # Damp each component near its destination edge, keeping the atlas footprint.
    if origin[1]+np.where(mask)[0].mean()<530:
        pin=np.clip(np.hypot(np.maximum(x+origin[0]-367,0),np.maximum(y+origin[1]-389,0))/52,0,1)
        weight*=pin*pin*(3-2*pin)
    a,b=shift
    def field(u,v,n):
        return (v*weight*np.clip((n-1-u if v>0 else u)/(12+2.8*abs(v)),0,1)).astype(np.float32)
    dx,dy=field(x,a,w),field(y,b,h)
    X,Y=x,y
    for _ in range(6):
        X,Y=[u-cv2.remap(d,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
             for u,d in [(x,dx),(y,dy)]]
    return cv2.remap(tile,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)

def build():
    m=core.Model(src)
    dst=out/'実行モデル'
    old='koyomi-wave-intro-v54'
    new='koyomi-point-intro-v55'
    shutil.copytree(src,dst)
    for path in dst.glob(old+'.*'):
        dest=path.with_name(path.name.replace(old,new))
        path.rename(dest)
        if dest.suffix=='.json':
            data=json.loads(dest.read_text().replace(old,new).replace('自己紹介 v54','自己紹介 v55'))
            if '.vtube.' in dest.name:
                data['ModelID']=uuid.uuid5(uuid.NAMESPACE_URL,new).hex
                for h in data['Hotkeys']:h['HotkeyID']=uuid.uuid5(uuid.NAMESPACE_URL,new+'/'+h['Name']).hex
            dest.write_text(json.dumps(data,ensure_ascii=False)+'\n')
    refs=json.loads(next(dst.glob('*.model3.json')).read_text())['FileReferences']
    texids=core.ptr('GetDrawableTextureIndices',core.I)(m.model)
    samples={}
    fixed=set()
    for name,anchors in clocks.items():
        c=motion(src,name)
        ts=timeline(name)
        shifts=[]
        for t,r in zip(ts,rows):
            j,p,*_=cell(m,c,t)
            d=target(r)[0]-p
            if r['kind']=='source':
                fixed.add(j)
                d[:]=0
            shifts.append(d*min(.64,27/max(1,np.linalg.norm(d))))
        shifts=np.array(shifts)
        # Smooth within each pair of original poses, leaving both boundaries fixed.
        for l,h in zip(frames,frames[1:]):
            ids=[i for i,r in enumerate(rows) if l<=int(r['video_frame'])<=h]
            q=shifts[ids]
            shifts[ids[1:-1]]=.18*q[:-2]+.64*q[1:-1]+.18*q[2:]
        for t in np.unique(np.r_[ts,np.arange(ts[0],ts[-1],1/120)]):
            j,p,st,box,mask=cell(m,c,t)
            if m.names[j]=='HandR':continue
            d=np.array([np.interp(t,ts,col) for col in shifts.T])
            if j not in samples:samples[j]=(box,mask,p-np.array(np.where(mask)[::-1]).mean(1),[])
            samples[j][-1].extend([d]*(6 if t in ts else 1))
        # At rest the articulated hand is shared by other motions. Use a local shoulder key.
        path=dst/'motions'/(name+'.motion3.json')
        doc=json.loads(path.read_text())
        z=next(z for z in doc['Curves'] if z['Id']=='ParamRigShoulderR')
        s=z['Segments']
        knots=dict(zip(s[::3],s[1::3]))
        extra={ts[0]:0.,ts[0]+.049:0.}
        if name=='point':extra.update({2.411:0.,2.46:0.})
        for i,t in enumerate(ts):
            if rows[i]['kind']=='new' and m.names[cell(m,c,t)[0]]=='HandR':
                extra[float(t)]=-min(.65,shifts[i,0]/8)
        keys=sorted(extra)
        for t in keys:
            if t not in knots:knots[t]=c[z['Id']](t)
        delta=len(knots)-len(s[::3])
        for k in ('TotalPointCount','TotalSegmentCount'):doc['Meta'][k]+=delta
        seq=[]
        for t,v in sorted(knots.items()):
            if seq:seq.append(0)
            seq.extend([t,v+float(np.interp(t,keys,[extra[k] for k in keys]))])
        z['Segments']=seq
        # Redistribute existing lowering cels. Only the right arm uses this clock.
        if name=='point':
            before=[100.8,104,107,110,113,117,120,125,129]
            after=[100.8,106,112,117,120,122,124,127,129]
        else:
            before=[272,274,276,277,280,281,282,283,284,288,293,297]
            after=[272,274,277,279,282,283,285,287,289,292,295,297]
        for z in doc['Curves']:
            if z['Id'] not in motion(src,'point'):continue
            s=z['Segments']
            for i in range(3,len(s),3):
                t=s[i]*60
                if before[0]+1e-5<t<before[-1]-1e-5:
                    s[i]=round(float(np.interp(t,after,before))/60,8)
        path.write_text(json.dumps(doc,ensure_ascii=False)+'\n')
    atlases={}
    changed=[]
    for j,(box,mask,origin,values) in samples.items():
        if j in fixed:continue
        fn=refs['Textures'][texids[j]]
        if fn not in atlases:atlases[fn]=m.meshes[j][0].copy()
        x,y,w,h=box
        tile=atlases[fn][y:y+h,x:x+w]
        shift=np.mean(values,0)
        # A05 and A06 straddle a large existing step at the start of the lift.
        scale={'PointArmArt05':(.44,.08),'PointArmArt06':(.24,.18),
               'KoyomiPointRise1Arm':(.58,.60)}.get(m.names[j],(1,1))
        result=bake(tile,mask,shift*scale,origin)
        if not np.array_equal(tile,result):
            tile[:]=result
            changed.append(m.names[j])
    for fn,a in atlases.items():
        if not np.array_equal(a,np.asarray(Image.open(src/fn))):
            Image.fromarray(a).save(dst/fn,compress_level=3)
    print(len(changed),'updated arm meshes')
if __name__=='__main__':build()
