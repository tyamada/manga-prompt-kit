"""Reconstruct Koyomi's idle design from the eight base-art images and their 100 marks."""
import csv, json, math, hashlib
from pathlib import Path
import cv2
import numpy as np

here=Path(__file__).resolve().parent
src=here.parent/'koyomi-base-art-v1'
angles=range(0,360,45)
def table(name,header,rows):
    with (here/(name+'.csv')).open('w',encoding='utf-8-sig') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)
def write(name,data):
    (here/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def round3(p):return np.round(p,3).tolist()
def cs(a):
    t=math.radians(a)
    return math.cos(t),math.sin(t)
labels=dict(zip('首元 肩 肘 腰 股関節 手首 膝 足首'.split(),'Neck Shoulder Elbow Waist Hip Wrist Knee Ankle'.split()))
samples=[]
with (src/'markers.csv').open(encoding='utf-8-sig') as f:
    for ang,side,key,x,y in list(csv.reader(f))[1:]:
        samples.append((int(ang),{'右':-1,'左':1,'中':0}[side],labels[key],int(x),int(y)))
assert len(samples)==100
cam={}; masks={}; images={}
def runs(a,y):
    spans=np.where(np.diff(np.r_[0,masks[a][y],0]))[0].reshape(-1,2)
    if a in (0,180) and 775<=y<=805 and len(spans)==3:
        (l,r)=spans[1];return [spans[0],(l,512),(512,r),spans[-1]]
    return [(int(l),int(r)) for l,r in spans if r-l>8]
for a in angles:
    path=src/'art'/('%03d.png'%a)
    img=cv2.imread(str(path));assert img.shape==(1536,1024,3)
    images[a]=img
    mask=(img.min(2)<205).astype('uint8')
    masks[a]=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((1,10),'uint8'))
    ys=np.where(mask)[0]
    top,sole=int(ys.min()),int(ys.max())
    band=[max(runs(a,y),key=lambda p:p[1]-p[0]) for y in range(646,654)]
    center=float(np.median([sum(pair)/2-1 for pair in band]))
    cam[a]=dict(cx=center,top=top,sole=sole,height=sole-top,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
H=cam[0]['height']
for c in cam.values():c['scale']=c['height']/H
def project(a,p):
    co,si=cs(a);x,y,z=p;c=cam[a]
    return np.array([c['cx']+c['scale']*(x*co-z*si),c['sole']-y*c['scale']])
def stats(a,y,n,idx):
    spans=[runs(a,j) for j in range(y-3,y+4)]
    edges=np.array([s[idx] for s in spans if len(s)==n])
    assert len(edges)>=4,(a,y,spans)
    l,r=np.median(edges,axis=0)
    return (r-l)/cam[a]['scale'],(l+r)/2-1
dims={}; sections=[]
for name,y,n,idx,depth in [('頭部',145,1,0,1),('首',290,1,0,1),('両袖込み肩幅',385,1,0,1),
 ('胸郭下部',510,3,1,1),('腹部',535,3,1,1),('腰帯',650,3,1,1),('骨盤',710,3,1,1),
 ('上腕',510,3,0,0),('肘',554,3,0,0),('前腕',601,3,0,0),('手首',700,3,0,0),('手のひら',785,4,0,0),
 ('大腿上部',785,4,1,1),('大腿中央',910,2,0,1),('膝',1050,2,0,1),('ふくらはぎ',1145,2,0,1),('足首',1356,2,0,1),('靴',1450,2,0,1)]:
    w=[stats(a,y,n,i)[0] for a in [0,180] for i in sorted({idx,n-idx-1})]
    d=[stats(a,y,1,0)[0] for a in [90,270]] if depth else []
    dims[name]=np.mean(w)
    sections.append([name,y,round(np.mean(w),2),round(np.mean(d),2) if d else '',round(100*np.mean(w)/H,2),round(100*np.mean(d)/H,2) if d else '',len(w),len(d)])
table('sections','部位 走査y 幅px 厚みpx 幅全高% 厚み全高% 幅標本数 厚み標本数',sections)
# Side contours give the depth of bare arms and gloves, read manually where they cross the body.
side=[('上腕',510,495,544,440,493),('肘',554,490,545,439,493),('前腕',601,489,544,438,488),('手首',713,494,529,445,480),('手のひら',785,475,538,433,498)]
table('arm-depth','部位 y 左側面始 左側面終 右側面始 右側面終 平均厚みpx',[[*r,(r[3]-r[2]+r[5]-r[4])/2] for r in side])
# Robust, bilateral orthographic fit. Collar and belt dots identify different surfaces on the back.
def normal(a,s,name):
    C,S=cs(a)
    return [s*C,-S] if s else [0,-S*(-1 if 90<a<270 else 1)]
def solve(key):
    obs=[(a,s,x,y) for a,s,k,x,y in samples if k==key]
    A=np.array([normal(a,s,key) for a,s,x,y in obs])
    b=np.array([(x-cam[a]['cx'])/cam[a]['scale'] for a,s,x,y in obs])
    y=np.median([(cam[a]['sole']-v)/cam[a]['scale'] for a,s,x,v in obs])
    w=np.array([3. if a%90==0 else 1. for a,s,x,v in obs])
    weights=w
    for _ in range(10):
        q=np.sqrt(weights)
        x,z=np.linalg.lstsq(A*q[:,None],b*q,rcond=None)[0]
        weights=w/np.maximum(1,np.abs(A@[x,z]-b)/14)
    return np.array([x,y,z])
fit={k:solve(k) for k in labels.values()}


def depth_at(y):
    return np.mean([(cam[a]['cx']-stats(a,y,1,0)[1])/cs(a)[1]/cam[a]['scale'] for a in (90,270)])
nodes={}; bones=[]; world={}
def add(k,parent,p,origin,axis='free'):
    p=np.array(p,float)
    offset=p-world[parent] if parent else p
    length=float(np.linalg.norm(offset)) if parent else 0.
    assert k not in nodes and (parent is None or length>0)
    nodes[k]=dict(parent=parent,xyz=round3(p),local=round3(offset),length=round(length,3),source=origin,axis=axis)
    world[k]=p
    if parent:bones.append([parent,k,*round3(offset),round(length,2),round(length/H*100,3),origin,axis])
def sym(k,s):return k+({-1:'.R',1:'.L',0:''}[s])
add('Pelvis',None,[0,fit['Hip'][1],0],'center')
add('Waist','Pelvis',[0,fit['Waist'][1],0],'center')
for k,pr,y in [('Spine','Waist',535),('Chest','Spine',426),('Thorax','Chest',359),('Neck','Thorax',310),('Head','Neck',230),('Skull','Head',145)]:
    add(k,pr,[0,H+31-y,depth_at(y)],'section')
add('Crown','Skull',[0,H,depth_at(145)],'outline','end')
add('Chin','Head',[0,1503-282,54],'guide','end')
add('Jaw','Head',[0,1503-247,50],'guide','X')
for s in [-1,1]:
    def limb(k,pr,p,origin='guide',axis='free'):
        add(sym(k,s),pr if pr in ['Thorax','Pelvis','Skull'] else sym(pr,s),np.array(p)*[s,1,1],origin,axis)
    limb('Eye','Skull',[40,1321,78],'guide')
    limb('Clavicle','Thorax',[28,1163,0])
    for k,pr in [('Shoulder','Clavicle'),('Elbow','Shoulder'),('Wrist','Elbow')]:
        v=fit[k].copy()
        if k=='Shoulder':v[1]-=12
        limb(k,pr,v,'inset' if k=='Shoulder' else 'fit','local hinge' if k=='Elbow' else 'free')
    wrist=fit['Wrist']
    limb('Palm','Wrist',[231,wrist[1]-56,-22])
    # Digit positions on the front drawing; depth and intermediate joints are design estimates.
    for name,bx,by,ex,ey,z in [('Thumb',211,783,214,835,4),('Index',229,795,237,863,-5),('Middle',239,796,254,874,-18),('Ring',250,794,264,873,-30),('Little',259,790,272,861,-41)]:
        pr='Palm'
        for sub,u in zip(['Base','Prox','Dist','Tip'],[0,.45,.76,1]):
            k=name+sub
            limb(k,pr,[bx+(ex-bx)*u,1503-by-(ey-by)*u,z+6*u*u],'guide','end' if sub=='Tip' else 'local curl')
            pr=k
    limb('Hip','Pelvis',[dims['大腿上部']/2,fit['Hip'][1],depth_at(710)],'section')
    for k,pr,y in [('Knee','Hip',1050),('Ankle','Knee',1356)]:
        limb(k,pr,[fit[k][0],fit[k][1],depth_at(y)],'section','X' if k=='Knee' else 'free')
    limb('Heel','Ankle',[75,0,-65],'guide','end')
    limb('Ball','Ankle',[76,32,72],'guide','X')
    limb('Toe','Ball',[76,22,125],'guide','end')
    limb('Sole','Ball',[76,0,72],'guide','end')
table('bones','parent child dx dy dz length_px height_pct source axis',bones)
marks=[];rows=[]
for a,s,k,x,y in samples:
    name=sym(k,s)
    target=fit[k]*[s,1,-1 if not s and 90<a<270 else 1]
    p=project(a,target);q=project(a,world[name])
    err=round(float(np.linalg.norm(p-[x,y])),2)
    pivot=round(float(np.linalg.norm(q-[x,y])),2)
    marks.append([a,name,x,y,*round3(p),err,*round3(q),pivot])
    assert images[a][y,x,0]<135 and images[a][y,x,2]<75
table('projection','angle node obsX obsY fitX fitY error_px pivotX pivotY pivot_gap_px',marks)
for a in [*angles,'all']:
    m=[r for r in marks if a=='all' or r[0]==a]
    e=np.array([r[6] for r in m])
    rows.append([a,len(m),*round3([np.median(e),np.mean(e),np.max(e)]),m[e.argmax()][1]])
table('errors','angle count median_px mean_px max_px largest',rows)
print(rows)
write('skeleton.json',dict(height=H,unit='front pixel',axes=['character left','up','forward'],nodes=nodes,cameras=cam,surface={k:round3(v) for k,v in fit.items()},observations=marks))
keys=list(nodes)
g=[]
for name,n in nodes.items():
    entry=dict(name=name,translation=np.round(np.array(n['local'])/H,8).tolist(),extras=dict(source=n['source'],axis=n['axis']))
    children=[i for i,key in enumerate(keys) if nodes[key]['parent']==name]
    if children:entry['children']=children
    g.append(entry)
write('koyomi.gltf',{'asset':{'version':'2.0','generator':'Koyomi idle measurements v1'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':g})
print('nodes',len(nodes),'bones',len(bones))
# Cross-check lengths against independent endpoints of the illustrations.
measure=[]
def length(label,value,note):
    measure.append([label,round(float(value),2),round(100*float(value)/H,2),note])
length('全高',H,'正面の頭頂から靴底')
length('頭頂から顎',282-cam[0]['top'],'正面の顎先を目視')
length('肩の回転中心間',2*fit['Shoulder'][0],'左右対称推定')
length('股関節の回転中心間',2*world['Hip.L'][0],'大腿上部の中心間')
length('足首間',2*world['Ankle.L'][0],'左右対称推定')
for key,name in [('Elbow','上腕'),('Wrist','前腕'),('Knee','大腿'),('Ankle','下腿')]:
    length(name,nodes[key+'.L']['length'],'骨格の中心間距離')
for a in (0,180):
    for x0,x1 in [(0,350),(680,1024)]:
        y,x=np.where(images[a][810:920,x0:x1].min(2)<205)
        end=[x0+np.mean(x[y==y.max()]),810+y.max()]
        s=1 if (x0>0)==(a==0) else -1
        obs=next(np.array(r[3:]) for r in samples if r[:3]==(a,s,'Wrist'))
        length(('左' if s>0 else '右')+'手 '+str(a)+'°',np.linalg.norm(end-obs)/cam[a]['scale'],'手首印から最下端の指先・投影長')
for a in (90,270):
    _,xx=np.where(images[a][1400:].min(2)<205)
    length('靴長 '+str(a)+'°',(xx.max()-xx.min())/cam[a]['scale'],'靴の側面外形')
table('lengths','部位 px 全高% 基準',measure)
# Export an unanimated neutral pose with a single identity frame.
lines=['HIERARCHY']
def branch(k,indent=''):
    n=nodes[k]
    line=lambda t:lines.append(indent+t)
    line(('JOINT ' if n['parent'] else 'ROOT ')+k)
    line('{')
    line('  OFFSET '+' '.join(map(str,n['local'])))
    line('  CHANNELS '+('3 ' if n['parent'] else '6 Xposition Yposition Zposition ')+'Zrotation Xrotation Yrotation')
    children=[j for j in nodes if nodes[j]['parent']==k]
    for child in children:branch(child,indent+'  ')
    if not children:
        line('  End Site')
        line('  {')
        line('    OFFSET 0 0 0')
        line('  }')
    line('}')
branch('Pelvis')
lines+=['MOTION','Frames: 1','Frame Time: 0.016666667',' '.join(['0']*(3+3*len(nodes)))]
(here/'idle.bvh').write_text('\n'.join(lines)+'\n')

view=(here/'viewer.template').read_text()
values={r[0]:r[1] for r in measure[:9]}
view=view.replace('DATA',json.dumps(json.loads((here/'skeleton.json').read_text()))).replace('VALUES',json.dumps(values,ensure_ascii=False)).replace('IMAGES[a]',"('../koyomi-base-art-v1/art/'+String(a).padStart(3,'0')+'.png')")
(here/'index.html').write_text(view)
