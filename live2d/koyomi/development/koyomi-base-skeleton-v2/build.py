"""Koyomi base v2. Inputs limited to the new base art and its v1 measurements."""
import json,csv,math,hashlib
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
src=here.parent/'koyomi-base-skeleton-v1'
art=here.parent/'koyomi-base-art-v1'
D=json.loads((src/'skeleton.json').read_text())
N=D['nodes']
def table(name,header,rows):
    with (here/name).open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
def dump(name,data):
    (here/name).write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
V=np.array
I=np.eye(3)
X,Y,Z=I
def unit(v):return v/np.linalg.norm(v)
def vec(v):return np.round(v,9).tolist()
def rot(axis,degrees):
    x,y,z=unit(axis);a=np.deg2rad(degrees)
    K=V([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+np.sin(a)*K+(1-np.cos(a))*(K@K)
def matrix(key,angles):
    m=I
    for rule,v in zip(rules[key],angles,strict=True):
        assert rule['min']-1e-6<=v<=rule['max']+1e-6
        m=m@rot(rule['axis'],v)
    return m
def point(k):return V(N[k]['xyz'])
# Chin follows jaw. Keep the original rest coordinates.
chin=N.pop('Chin');chin['parent']='Jaw';N['Chin']=chin
rules={k:[] for k in N}
for k,n in N.items():
    p=n['parent']
    n['local']=vec(point(k)-point(p) if p else point(k))
    n['length']=round(float(np.linalg.norm(n['local'])),6) if p else 0
    n.pop('axis')
def setaxes(k,*args):
    rules[k]=[dict(label=label,axis=vec(unit(axis)),min=lo,max=hi) for label,axis,lo,hi in args]
for k,f,b,t,l in [('Pelvis',18,12,30,12),('Waist',14,9,10,9),('Spine',16,10,12,12),('Chest',12,8,14,10),('Thorax',6,4,6,5),('Neck',18,16,28,16),('Head',22,18,35,20)]:
    setaxes(k,('前傾',X,-b,f),('左向き',Y,-t,t),('右傾',Z,-l,l))
setaxes('Jaw',('開口',X,0,24))
for suffix,s in [('.R',-1),('.L',1)]:
    def axis(k,*args):setaxes(k+suffix,*args)
    def delta(k):return V(N[k+suffix]['local'])
    axis('Eye',('左視',Y,-22,22),('下視',X,-15,19))
    axis('Clavicle',('前出し',-s*Y,-22,28),('挙上',s*Z,-12,24))
    arm=unit(delta('Elbow'));fore=unit(delta('Wrist'))
    axis('Shoulder',('外転',s*Z,-25,155),('前挙',-X,-40,155),('上腕ひねり',s*arm,-70,70))
    axis('Elbow',('屈曲',unit(np.cross(arm,Z)),0,140),('前腕ひねり',s*fore,-78,78))
    # Palm plane from the index and little finger bases.
    lateral=unit(delta('IndexBase')-delta('LittleBase'))
    palm=unit(delta('Palm'));normal=unit(np.cross(lateral,palm))
    if normal[0]*s>0:normal=-normal
    curl=unit(np.cross(palm,normal))
    axis('Wrist',('掌屈',curl,-55,65),('親指側',normal*s,-28,18))
    axis('Palm',('掌の丸み',curl,0,12))
    for name,spread in [('Thumb',35),('Index',18),('Middle',9),('Ring',13),('Little',22)]:
        for j,part in enumerate(['Base','Prox','Dist']):
            digit=unit(delta(name+['Prox','Dist','Tip'][j]))
            bend=unit(np.cross(digit,normal))
            opts=[('曲げ',bend,[-15,0,0][j],([45,55,70] if name=='Thumb' else [80,95,65])[j])]
            if j==0:
                opts.append(('開閉',normal*s,-spread,spread))
                if name=='Thumb':opts.append(('対立',digit*s,0,42))
            axis(name+part,*opts)
    axis('Hip',('前挙',-X,-20,105),('外転',s*Z,-22,43),('大腿ひねり',s*unit(delta('Knee')),-35,40))
    axis('Knee',('屈曲',X,0,130))
    axis('Ankle',('底屈',X,-20,40),('内外傾',s*Z,-12,20),('つま先外向き',s*Y,-10,12))
    axis('Ball',('つま先上げ',-X,-18,45))
for k,n in N.items():n['axes']=rules[k]
def fk(pose):
    xyz={};R={}
    for k,n in N.items():
        p=n['parent'];m=R.get(p,I)
        xyz[k]=xyz.get(p,0)+m@V(n['local'])
        R[k]=m@matrix(k,pose[k]) if k in pose else m
    return xyz,R
def project(a,p):
    c=D['cameras'][str(a)]
    x,y,z=p;t=math.radians(a)
    return V([c['cx']+c['scale']*(x*math.cos(t)-z*math.sin(t)),c['sole']-y*c['scale']])
def solve(a,s):
    keys=[k+s for k in ('Clavicle','Shoulder','Elbow','Wrist')]
    target=V([next(row[2:4] for row in D['observations'] if row[:2]==[a,k]) for k in keys[1:]])
    axes=rules[keys[0]]+rules[keys[1]]+rules[keys[2]][:1]
    lo=V([d['min'] for d in axes]);hi=V([d['max'] for d in axes])
    def pose(x):return {keys[0]:x[:2],keys[1]:x[2:5],keys[2]:[x[5],0.]}
    def errors(x):
        p=pose(x);q=point(keys[0]);m=I;out=[]
        for k,j in zip(keys,keys[1:]):
            m=m@matrix(k,p[k]);q=q+m@V(N[j]['local'])
            surface=q+(m@(12*Y) if j==keys[1] else 0)
            out.extend((project(a,surface)-target[len(out)//2])*(2.65 if a==225 and j=="Elbow.L" else 1))
        return np.r_[out,x*V([.12,.12,.13,.13,.15,.14])]
    x=np.zeros(6);err=errors(x);damp=.05
    for _ in range(55):
        step=np.where(x+.0001>hi,-.0001,.0001)
        J=V([(errors(x+v)-err)/h for v,h in zip(np.diag(step),step)]).T
        free=np.ones(6,dtype=bool)
        for j in range(6):
            M=J[:,free];dx=np.zeros(6)
            dx[free]=np.linalg.solve(M.T@M+damp*np.eye(M.shape[1]),-M.T@err)
            blocked=((x<=lo)&(dx<0))|((x>=hi)&(dx>0))
            if not blocked.any():break
            free[blocked]=False
        y=np.clip(x+dx,lo,hi);new=errors(y)
        if np.linalg.norm(y-x)<1e-7:break
        if new@new<err@err:x,err,damp=y,new,max(.00001,damp*.45)
        else:damp*=5

    return {k:vec(v) for k,v in pose(x).items()}
angles=list(range(0,360,45))
poses={a:({**solve(a,'.R'),**solve(a,'.L')} if a%90 else {}) for a in angles}


import cv2
observed={}
with (art/'markers.csv').open(encoding='utf-8-sig') as f:
    for ang,side,name,x,y in list(csv.reader(f))[1:]:
        if name in ['肩','肘','手首']:
            observed[int(ang),{'肩':'Shoulder','肘':'Elbow','手首':'Wrist'}[name]+('.R' if side=='右' else '.L')]=[int(x),int(y)]
hands=[]
for a in angles:
    path=art/'art'/('%03d.png'%a)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==D['cameras'][str(a)]['sha256']
    if not poses[a]:continue
    b,g,r=cv2.imread(str(path)).astype(float).transpose(2,0,1)
    for side,sign in [('.R',-1),('.L',1)]:
        wrist='Wrist'+side;elbow='Elbow'+side;tip='MiddleTip'+side
        y,x=np.where(((b-r)*sign>45)&(np.abs(np.arange(1024)-512)>150)&(np.arange(1536)[:,None]>755)&(np.arange(1536)[:,None]<910))
        goal=V([np.median(x[np.abs(y-(max(y)-4))<3]),max(y)-1])
        q,m=fk(poses[a]);v=point(tip)-point(wrist)
        def residual(z):
            R=m[elbow]@rot(rules[elbow][1]['axis'],z[0])@matrix(wrist,z[1:])
            return np.r_[project(a,q[wrist]+R@v)-goal,z*.25]
        z=np.zeros(3)
        for _ in range(20):
            e=residual(z);J=V([(residual(z+dz)-e)/.001 for dz in I*.001]).T
            nxt=np.clip(z-np.linalg.solve(J.T@J+.03*I,J.T@e),[-20,-20,-20],[20,20,17])
            if residual(nxt)@residual(nxt)>=e@e:break
            z=nxt
        poses[a][elbow][1]=float(z[0]);poses[a][wrist]=vec(z[1:])
        hands.append([a,side,*goal,*np.round(residual(z)[:2]+goal,2),round(float(np.linalg.norm(residual(z)[:2])),2)])
table('hand-reference.csv','angle side glove_x glove_y middle_x middle_y distance',hands)
def line(k):
    for i,d in enumerate(rules[k]):
        yield [k,i+1,d['label'],*d['axis'],d['min'],d['max']]
    if not rules[k]:yield [k,0,'固定',0,0,0,0,0]
table('limits.csv','node order action x y z min_deg max_deg',[r for k in N for r in line(k)])
table('corrections.csv','view node action degrees',[[a,k,d['label'],round(v,5)] for a in angles for k,vals in poses[a].items() for d,v in zip(rules[k],vals)])
rows=[];metrics=[];coord={}
for a in angles:
    xyz,R=fk(poses[a]);coord[a]={k:vec(v) for k,v in xyz.items()}
    for ang,k,x,y,fx,fy,old,*_ in D['observations']:
        if a!=ang or (a,k) not in observed:continue
        assert [x,y]==observed[a,k]
        surface=xyz[k]
        if k.startswith('Shoulder'):surface=surface+R[N[k]['parent']]@(12*Y)
        u,v=project(a,surface)
        dist=math.hypot(u-x,v-y)
        rows.append([a,k,x,y,fx,fy,old,round(u,4),round(v,4),round(dist,4),*np.round(project(a,xyz[k]),4)])
for k in ['Shoulder','Elbow','Wrist','all']:
    subset=[row for row in rows if row[0]%90 and (k=='all' or row[1].startswith(k))]
    u,v=V([[row[6],row[9]] for row in subset]).T
    metrics.append([k,len(u),*np.round([u.mean(),v.mean(),max(u),max(v)],3),int((u>v).sum())])
print(metrics)
table('projection.csv','view node art_x art_y v1_x v1_y old_px v2_x v2_y new_px pivot_x pivot_y',rows)
table('summary.csv','group count mean_v1 mean_v2 max_v1 max_v2 improved',metrics)
D.pop('observations')
D['restSurface']=D.pop('surface')
D.update(poses=poses,positions=coord,projection=rows,rotation='local intrinsic degrees; column vectors; R=R1 R2 R3; positive per right-hand rule')
dump('skeleton.json',D)
print('axes',sum(map(len,rules.values())),sum(bool(v) for v in rules.values()))

# View-specific exports, in character coordinates. No animation between drawings.
folder=here/'poses';folder.mkdir(exist_ok=True)
keys=list(N)
def export(a,pose):
    g=[]
    for k,n in N.items():
        M=matrix(k,pose[k]) if k in pose else I
        w=math.sqrt(1+np.trace(M))/2
        q=[(M[2,1]-M[1,2])/(4*w),(M[0,2]-M[2,0])/(4*w),(M[1,0]-M[0,1])/(4*w),w]
        item=dict(name=k,translation=vec(V(n['local'])/D['height']),rotation=vec(q),extras={'axes':rules[k],'degrees':pose.get(k,[0]*len(rules[k]))})
        kids=[i for i,j in enumerate(keys) if N[j]['parent']==k]
        if kids:item['children']=kids
        g.append(item)
    dump('poses/%03d.gltf'%a,dict(asset={'version':'2.0'},nodes=g,scene=0,scenes=[dict(nodes=[0])]))
    lines=['HIERARCHY'];values=[]
    def add(k,pad):
        n=N[k];kids=[j for j in keys if N[j]['parent']==k]
        root=k=='Pelvis'
        lines.extend([pad+('ROOT ' if root else 'JOINT ')+k,pad+'{',pad+'  OFFSET '+' '.join(map(str,n['local'])),pad+'  CHANNELS '+('6 Xposition Yposition Zposition ' if root else '3 ')+'Zrotation Xrotation Yrotation'])
        if root:values.extend([0,0,0])
        m=matrix(k,pose[k]) if k in pose else I
        values.extend(np.rad2deg([math.atan2(-m[0,1],m[1,1]),math.asin(m[2,1]),math.atan2(-m[2,0],m[2,2])]))
        for j in kids:add(j,pad+'  ')
        if not kids:lines.extend([pad+'  End Site',pad+'  {',pad+'    OFFSET 0 0 0',pad+'  }'])
        lines.append(pad+'}')
    add('Pelvis','')
    lines+=['MOTION','Frames: 1','Frame Time: 0.016666667',' '.join('%.8f'%v for v in values)]
    (folder/('%03d.bvh'%a)).write_text('\n'.join(lines)+'\n')
for a in angles:export(a,poses[a])
# Validate each degree of freedom and blends between adjacent correction samples.
def check(pose):
    xyz,R=fk(pose)
    gap=max(abs(np.linalg.norm(xyz[k]-xyz[n['parent']])-n['length']) for k,n in N.items() if n['parent'])
    drift=max(np.max(abs(r.T@r-I)) for r in R.values())
    assert gap<.00001 and drift<1e-7
    return gap,drift
tests=[]
for k,spec in rules.items():
    for idx,rule in enumerate(spec):
        v=np.zeros(len(spec));result=[]
        for val in np.unique(np.r_[np.linspace(rule['min'],rule['max'],21),0]):
            v[idx]=val;result.append(check({k:v}))
        tests.append([k,rule['label'],len(result),*np.max(result,axis=0)])
table('range-tests.csv','node axis samples max_length_delta max_rotation_drift',tests)
for a in angles:
    p=poses[a];q=poses[(a+45)%360]
    for u in np.linspace(0,1,31):
        check({k:V(p.get(k,0))*(1-u)+V(q.get(k,0))*u for k in set(p)|set(q)})
print('tested',sum(t[2] for t in tests),len(tests),len(angles)*31)

(here/'index.html').write_text((here/'viewer.template').read_text().replace('__DATA__',json.dumps(D,ensure_ascii=False,separators=(',',':'))))
