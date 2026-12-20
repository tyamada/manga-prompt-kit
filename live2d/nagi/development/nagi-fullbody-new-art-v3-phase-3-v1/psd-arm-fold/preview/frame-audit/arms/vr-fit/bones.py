from PIL import Image,ImageDraw,ImageFont
import subprocess as sp,json,struct,hashlib,sys
from pathlib import Path
import numpy as np,csv
out=Path(__file__).resolve().parent
front=out.parents[5]/'nagi-fullbody-new-art-v3/art/idle.png'
ref='e8cc20df:vrmodel/nagi/nagi-vroid-v02-alpha05'
def read(suffix):
 raw=sp.check_output(['git','show',ref+suffix+'.vrm'],cwd=out)
 assert raw[:4]==b'glTF'
 size=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+size]),raw[size+28:],hashlib.sha256(raw).hexdigest()
g,buf,digest=read('')
nodes=g['nodes']
joints=g['extensions']['VRMC_vrm']['humanoid']['humanBones']
def globals_of(doc):
 world={}
 def visit(idx,parent):
  n=doc['nodes'][idx]
  mat=np.eye(4)
  x,y,z,w=n.get('rotation',[0,0,0,1])
  v=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
  mat[:3,:3]=(np.eye(3)+2*(w*v+v@v))@np.diag(n.get('scale',[1]*3))
  mat[:3,3]=n.get('translation',[0]*3)
  world[idx]=parent@np.array(n.get('matrix',mat.T)).reshape(4,4).T
  for c in n.get('children',[]):visit(c,world[idx])
 for idx in doc['scenes'][doc.get('scene',0)]['nodes']:visit(idx,np.eye(4))
 return {key:world[j['node']][:3,3] for key,j in doc['extensions']['VRMC_vrm']['humanoid']['humanBones'].items()}
world=globals_of(g)
studio=globals_of(read('-studio')[0])
assert all(np.allclose(p,studio[k],atol=1.e-6) for k,p in world.items())
def access(idx):
 a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
 dt=np.dtype({5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']])
 n={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
 return np.ndarray((a['count'],n),dt,buf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*n),dt.itemsize))
def vertices(i):
 skin=g['skins'][i]
 for pr in g['meshes'][i]['primitives']:
  at=pr['attributes'];ind=np.unique(access(pr['indices']))
  yield access(at['POSITION'])[ind],np.array(skin['joints'])[access(at['JOINTS_0'])[ind]],access(at['WEIGHTS_0'])[ind]
def write(file,a):
 with (out/file).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(a)
def rows(file):
 return list(csv.reader((out.parent/file).read_text(encoding='utf-8-sig').splitlines()))[1:]
scale=931/1.69
dist=np.linalg.norm
data=[['side','from','to','m','px','X_m','Y_m','Z_m']]
VR=[]
for side in ['right','left']:
 chainNames=[side+k for k in ('Shoulder','UpperArm','LowerArm','Hand','MiddleProximal','MiddleIntermediate','MiddleDistal')]
 pts=[world[k] for k in chainNames]
 idx=joints[chainNames[-1]]['node']
 direction=(pts[-1]-pts[-2])/dist(pts[-1]-pts[-2])
 verticesTip=np.vstack([p[((j==idx)&(w>.5)).any(1)] for p,j,w in vertices(1)])
 tip=verticesTip[np.argmax(verticesTip@direction)]
 pts.append(tip)
 chainNames.append('skinTip')
 lengths=dist(np.diff(pts,axis=0),axis=1)
 for k,l in enumerate(lengths):data.append([side,chainNames[k],chainNames[k+1],round(l,7),round(l*scale,3),*np.round(pts[k+1],7)])
 VR.append(np.r_[lengths[1:4],lengths[4:].sum()]*scale)
vr=np.mean(VR,axis=0)
span=dist(world['leftUpperArm']-world['rightUpperArm'])*scale
print(digest,vr,span)
write('vr.csv',data)
marks={}
for key,side,n,x,y,s in rows('idle-8views/marks.csv'):
 marks.setdefault(key,[[],[]])['RL'.index(side)].extend([float(x),float(y)])
for sides in marks.values():
 for k in range(2):
  if not sides[k]:sides[k]=None
labels=['正面原画','右斜め前','右側面','右斜め後ろ','真後ろ','左斜め後ろ','左側面','左斜め前']
names=['肩','肘','手首','中指付け根','中指先']
sizes=np.array([156,136,55,45])
pics=[];obs=[[],[]];raw=[['file','side','joint','x','y','scale']]
for i,(key,sides) in enumerate(marks.items()):
 pic=Image.open(front if i==0 else out.parent/"idle-8views"/(key+'.png')).convert('RGBA')
 yy,xx=np.where(np.asarray(pic)[:,:,3]>128)
 assert min(xx)>0 and max(xx)<pic.width-1 and min(yy)>0 and max(yy)<pic.height-1
 scale=931/(max(yy)-min(yy)+1)
 pics.append((pic,scale,min(yy),(max(xx)+min(xx))/2))
 t=np.pi*i/4
 proj=np.array([[np.cos(t),0],[0,1],[np.sin(t),0]])
 for side,coords in enumerate(sides):
  if coords is None:continue
  q=np.array(coords).reshape(-1,2)
  for n,p in zip(names,q):raw.append([key,'RL'[side],n,*p,round(scale,7)])
  v=q.astype(float)*scale
  v[:,0]-=v[0,0]
  v[:,1]+=51-min(yy)*scale
  obs[side].append((i,proj,v,np.sqrt(4 if i==0 else 1)))

old=rows('bones-169/joints.csv')
E=np.array([[float(t[3]),float(t[4])]for t in old[10:20]]).reshape(2,5,2)
I=np.array([[float(x) for x in t[3:6]] for t in rows('idle-8views/positions.csv') if t[1]=='fit']).reshape(2,5,3)
I-=I[:,:1]
I[:,:,1]+=266.1
origin=np.array([[[248.5,0,0]],[[391.5,0,0]]])
def unitv(v):return v/dist(v,axis=-1,keepdims=True)
iv=np.diff(I,axis=1)
ev=np.diff(E,axis=1)
dz=np.sqrt(np.maximum(1,np.array([126,136,40,40])**2-(ev**2).sum(2)))*[[1,1,1,1],[-1,1,1,1]]
basis=unitv(np.stack([iv,np.dstack([ev,dz])]))
U=unitv(np.cross(basis,[1.,0,0]))
V=np.cross(basis,U)
def solve(fixed=None):
 def calc(p):
  lengths=p[:4] if fixed is None else fixed
  angles=p[4:].reshape(2,2,4,2)
  dirs=unitv(basis+U*angles[...,0:1]+V*angles[...,1:2])
  line=np.zeros((2,2,5,3))
  line[0,:,0,1]=266.1
  line[1,:,0,:2]=E[:,0,:]
  line[:,:,1:]=line[:,:,:1]+np.cumsum(dirs*lengths[None,None,:,None],axis=2)
  return line
 def residual(p):
  a,b=calc(p)
  terms=[(a[h]@pr-q)*w for h in range(2) for i,pr,q,w in obs[h]]
  terms.extend([(b[:,:,:2]-E)*2,(p[:4]-vr)])
  return np.concatenate([t.ravel() for t in terms])
 p=np.r_[vr if fixed is not None else [126,136,40,40],np.zeros(32)]
 damp=.1
 for it in range(120):
  r=residual(p)
  J=np.stack([(residual(p+e)-residual(p-e))/2e-5 for e in np.eye(len(p))*1e-5],axis=1)
  step=np.linalg.solve(J.T@J+damp*np.eye(len(p)),J.T@r)
  if dist(step)<1e-7:break
  if dist(residual(p-step))<dist(r):p-=step;damp=max(damp*.35,.00001)
  else:damp*=6
 return p[:4],calc(p)
_,base=solve(vr)
lengths,model=solve()
print('common',lengths)
print('new',model.round(2))
for a,b in [base,model]:
 err=[dist(a[h]@pr-q,axis=1)[1:] for h in range(2) for i,pr,q,w in obs[h]]
 print(np.sqrt(np.mean(np.square(err))),dist(b[:,:,:2]-E,axis=2).round(2))
assert digest=='d310d0bb3503c69f6ba25d36a9a4471348aefcc49e989874bad1df81b28f658e'
assert np.allclose(VR[0],VR[1],atol=.03)
records=[['mode','pose','side','joint','X','Y','Z','length','tilt_deg']]
errs=[['mode','view','side','joint','dx','dy','distance']]
for mode,a,l in [('VR',base,vr),('shared',model,lengths)]:
 assert np.allclose(dist(np.diff(a,axis=2),axis=-1),l,atol=1e-5)
 for h in range(2):
  for i,pr,q,w in obs[h]:
   for n,v in zip(names,a[0,h]@pr-q):errs.append([mode,list(marks)[i],'RL'[h],n,*np.round(v,3),round(dist(v),3)])
  for name,pts in [('mean',E),('art1',np.array([r[3:5] for r in old[20:30]],float).reshape(2,5,2)),('art2',np.array([r[3:5] for r in old[30:40]],float).reshape(2,5,2)),('video',np.array([r[8:10] for r in old[10:20]],float).reshape(2,5,2))]:
   for n,v in zip(names,a[1,h,:,:2]-pts[h]):errs.append([mode,name,'RL'[h],n,*np.round(v,3),round(dist(v),3)])
  for t in range(2):
   for k,n in enumerate(names):
    pt=a[t,h,k]+(origin[h,0] if not t else 0)
    records.append([mode,['idle','explain'][t],'RL'[h],n,*np.round(pt,4),round(l[k-1],4) if k else '',round(np.degrees(np.arcsin((a[t,h,k,2]-a[t,h,k-1,2])/l[k-1])),3) if k else ''])
write('joint-fit.csv',records);write('residuals.csv',errs)
arr=np.stack([model[0],base[0]],axis=1)
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('meiryo.ttc',n)
ink='#162941';muted='#4e6478';teal='#008577';gold='#cb5408';purple='#7147b7';blue='#2464ae'
def start(h,title,sub):
 global page,pen
 page=Image.new('RGB',(1560,h),'#edf2f6')
 pen=ImageDraw.Draw(page)
 pen.rectangle((0,0,1560,110),fill=ink)
 txt(38,32,title,31,'white')
 txt(40,80,sub,19,'#c8dcea')
def txt(x,y,t,n=20,c=ink,anchor='lm'):
 pen.text((x,y),t,font=font(n),fill=c,anchor=anchor)
def path(a,c,w=4):
 pen.line([tuple(p) for p in a],fill=c,width=w)
def dot(p,c,r=7):
 x,y=p
 pen.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=2)
def chain(arr,colors,sz=6):
 for i,(p,q) in enumerate(zip(arr,arr[1:])):
  path([p,q],'white',sz+3)
  path([p,q],colors[i],sz)
 for i,p in enumerate(arr):dot(p,colors[max(0,i-1)],sz+1)
def savepic(stem):page.save(out/(stem+'.png'))

for overlay in [True]:
 start(1360,'瀬尾 凪    /    待機姿勢      '+('VRM v02-alpha05 と共通骨格' if overlay else '全身原画 v3 と7方向の参考画'),('橙はVRMの骨長、青緑は待機と説明の共通骨長、白丸は読み取り位置。肩の横位置を合わせて比較。' if overlay else '正面は全身原画 v3。ほかの7枚は正面をもとに制作した参考画。左右は本人基準。'))
 for i,(pic,s,top,cx) in enumerate(pics):
  x=21+(i%4)*382;y=130+(i//4)*609
  pen.rounded_rectangle((x,y,x+371,y+597),12,'white')
  txt(x+185,y+30,labels[i],22,ink,'mm')
  sc=s*.55
  orig=np.array([x+185-cx*sc,y+64-top*sc])
  size=tuple(round(n*sc) for n in pic.size)
  thumb=pic.resize(size,Image.Resampling.LANCZOS)
  page.paste(thumb,tuple(orig.round().astype(int)),thumb)
  if overlay:
   for side in range(2):
    for j,pr,q,w in obs[side]:
     if j!=i:continue
     anchor=np.array([orig[0]+marks[list(marks)[i]][side][0]*sc,y+64-51*.55])
     for k,col in [(1,gold),(0,teal)]:
      vec=anchor+arr[side,k]@pr*.55
      path(vec,col,3)
      for p in vec:dot(p,col,5)
     for u,v in anchor+q*.55:pen.ellipse((u-3,v-3,u+3,v+3),outline='white',width=2)
 savepic('overlay' if overlay else 'turnaround')

start(1170,'瀬尾 凪    /    待機と説明 0.833 秒に共通のボーン','青緑   共通骨格       橙   VRM v02-alpha05 の骨長       灰   現行 Live2D の画像上の位置（正面のみ）    ／    1目盛り 50 px')
for t in range(2):
 for i,mat in enumerate([[[1,0],[0,1],[0,0]],[[0,0],[0,1],[-1,0]],[[1,0],[0,0],[0,1]]]):
  x=25+510*i;y=130+t*515
  pen.rounded_rectangle((x,y,x+490,y+490),15,'white')
  txt(x+18,y+32,['待機','説明'][t]+'    /    '+['正面','真横（本人右側）   ← 手前','真上    ↓ 手前'][i],22)
  c=np.array([x+(330 if i==1 and t else 245),y+([92,92,146 if t else 250][i])])
  for k in range(-8,10):
   u,v=c+k*50
   if x+10<u<x+480:path([(u,y+66),(u,y+470)],'#e2e9ef',1)
   if y+66<v<y+470:path([(x+10,v),(x+480,v)],'#e2e9ef',1)
  video=np.array([r[8:10] for r in old[t*10:t*10+10]],float).reshape(2,5,2)
  for a,col in [(np.dstack([video,np.zeros((2,5))]),'#8798a8'),(base[t]+(origin if not t else 0),gold),(model[t]+(origin if not t else 0),teal)]:
   if col=='#8798a8' and i:continue
   p=(a-[320,266,0])@mat+c
   if i!=1:path(p[:,0],ink,4)
   for pp in p[:1 if i==1 else 2]:
    path(pp,col,4)
    for pt in pp:dot(pt,col,6)
  for idx,name in [(0,'肩'),(1,'肘'),(2,'手首')]:
   if i==2 and not t:continue
   u,v=p[0,idx]
   dx,dy=((-33,0) if not t or i==2 else ([(-18,-17),(0,-21),(-50,0)] if i==0 else [(-18,-18),(0,-22),(0,-22)])[idx])
   txt(u+dx,v+dy,name,17,ink,'mm')
savepic('views')
summary=[['view','count','VR_RMSE','shared_RMSE']]
for view in [*marks,'idle8','mean','art1','art2','video']:
 scores=[]
 for mode in ['VR','shared']:
  ds=[v[-1]for v in errs[1:] if v[0]==mode and (v[1] in marks if view=='idle8' else v[1]==view) and v[3]!='肩']
  scores.append(round(np.sqrt(np.mean(np.square(ds))),3))
 summary.append([view,len(ds),*scores])
write('summary.csv',summary)
assert len(records)==41 and len(errs)==181
for name in ['views','overlay']:
 Image.open(out/(name+'.png')).verify()
