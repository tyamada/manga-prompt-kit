from pathlib import Path
import hashlib, collections
out=Path(__file__).resolve().parent
d=out.parent
__file__=str(d/'compare.py')
exec(Path(__file__).read_text(encoding='utf8').split('def write(')[0])
rows=list(csv.reader((d/'arms.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
frames=[r for r in rows if r[3]=='指定']
seq={}
for f,options in refs.items():
 for name,p in options:
  hits=[r for r in frames if int(r[0])==f and r[5]==name]
  assert len(hits)==6,(f,name,len(hits))
  seq[f,name]=p,hits
print(len(seq),len(frames),len(refs))

def save(file,t):
 with (out/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(t)

N=567
sideNames='RL'
names=['肩','肘','手首','中指付け根','指先代表点']
def read(file):return list(csv.reader((d/file).read_text(encoding='utf-8-sig').splitlines()))[1:]
J=[x for x in read('vr-fit/joint-fit.csv') if x[0]=='shared']
L=np.array([float(x[7]) for x in J[1:5]])
fixed=np.array([[float(v) for v in x[4:7]] for x in J]).reshape(2,2,5,3).transpose(1,0,2,3)
idle3,ex=fixed
def mag(v):return np.linalg.norm(v,axis=-1)
def unit3(v):return v/np.maximum(1e-9,mag(v)[...,None])
def diff(v):return np.diff(v,axis=0,prepend=v[:1])
def interp(x,y):
 y=np.array(y)
 return np.stack([np.interp(np.arange(N),x,z) for z in y.reshape(len(y),-1).T],1).reshape((N,)+y.shape[1:])
def blur(a,sigma):
 k=int(np.ceil(3*sigma)); w=np.exp(-.5*(np.arange(-k,k+1)/sigma)**2);w/=sum(w)
 pad=np.pad(a,[(k,k)]+[(0,0)]*(a.ndim-1),mode='edge')
 return sum(c*pad[h:h+N] for h,c in enumerate(w))
motion=np.full(N,-1)
for k,(l,r) in enumerate(zip(starts,ends)):motion[l:r+1]=k
def key(i):
 k=motion[i]
 return [i,(jp[k] if k>=0 else '待機'),round((i-starts[k])/30,3) if k>=0 else '']
# At the start and return the skirt cutoff clips fingers. Re-read tips on the art.
tips={198:(199,598,441,598),201:(199,598,441,598),204:(204,594,437,594),
255:(285,578,359,578),256:(285,578,359,578),258:(279,579,365,579),
261:(257,585,380,585),263:(230,583,410,583),265:(219,594,421,594),
268:(199,598,441,598),270:(199,598,441,598),273:(199,598,441,598),
275:(199,598,441,598),278:(199,598,441,598)}
def get(g):
 q=np.full((2,5,2),np.nan)
 for s in range(2):
  for j,r in enumerate(g[3*s:3*s+3]):
   if not r[9]:continue
   if j==0:q[s,0]=r[9:11]
   q[s,[1,2,4][j]]=r[11:13]
 f=int(g[0][0])
 if f in tips:q[:,4]=np.array(tips[f]).reshape(2,2)
 if f==263 and g[0][5]!='v85':q[:,4]=[[228,594],[412,594]]
 return q
obs=np.full((N,2,5,2),np.nan)
scope=['補間']*N
for i in range(N):
 if motion[i]<0:scope[i]='待機';continue
 if i not in refs:continue
 groups=[seq[i,label][1] for label,p in refs[i]]
 scope[i]=min([g[0][8] for g in groups],key=['全身','胸上','顔'].index)
 pts=np.array([get(g) for g in groups if g[0][8]==scope[i]])
 a=np.isfinite(pts)
 obs[i]=np.nansum(pts,axis=0)/np.where(a.sum(axis=0),a.sum(axis=0),np.nan)
# Open hands and the calibrated F130 have better middle-finger cues than the skin PCA.
for f,hand in [(59,[[202,274],[190,229],[178,192]]),(62,[[205,276],[201,226],[197,185]])]:
 obs[f,0,2:]=hand
obs[130]=ex[:,:,:2]
pins=(motion<0)
pins[starts]=True;pins[ends]=True
obs[pins]=idle3[:,:,:2]
valid=np.isfinite(obs[...,0])
q=np.zeros_like(obs)
for s in range(2):
 for k in [0,1,2,4]:
  ok=valid[:,s,k]
  q[:,s,k]=interp(np.where(ok)[0],obs[ok,s,k])
# Proxy MCP along the hand, with a transverse offset changing between hand poses.
bias=idle3[:,3,:2]-(idle3[:,2,:2]+idle3[:,4,:2])/2
for s in range(2):
 ok=valid[:,s,3]
 q[:,s,3]=(q[:,s,2]+q[:,s,4])/2+interp(np.where(ok)[0],obs[ok,s,3]-(q[ok,s,2]+q[ok,s,4])/2)
q[pins]=idle3[:,:,:2]
shoulder=blur(q[:,:,0],1.15)
shoulder[pins]=idle3[:,0,:2]
shoulder[130]=ex[:,0,:2]
S=np.concatenate([shoulder,np.zeros((N,2,1))],2)
delta=np.diff(q,axis=2)
# Depth priors: reach forward for active arm; favor the idle plane for quiet arms.
z=np.sqrt(np.maximum(0,L**2-mag(delta)**2))
gain=np.zeros((N,2,4))
gain[15:97,0]=[1,1,.62,.62]
gain[105:190,0]=[1,1,.88,.88]
gain[105:190,1]=[-.25,.5,.4,.4]
gain[198:279]=[.2,.8,.32,.32]
gain[287:390]=[.25,.35,.25,.25]
initZ=np.diff(idle3[:,:,2],axis=1)
prior=blur(z*gain+initZ*(1-np.abs(gain)),2.)
prior[130]=np.diff(ex[:,:,2],axis=1)
D=unit3(np.concatenate((blur(delta,1.),prior[...,None]),axis=3))
D[pins]=unit3(np.diff(idle3,axis=1))
D[130]=unit3(np.diff(ex,axis=1))
locked=pins.copy();locked[130]=True
anchor=D[locked].copy()
weight=np.where(valid[:,:,1:],1.,.19)*[1.6,1.6,.4,.85]
def xyz(v):
 return np.concatenate([S[:,:,None,:],S[:,:,None,:]+np.cumsum(v*L[:,None],axis=2)],axis=2)
# Projected accelerated descent on unit spheres, fixed lengths and poses.
def solve(v):
 prev=v
 for it in range(2000):
  u=unit3(v+min(.935,it/(it+4))*(v-prev))
  r=xyz(u)[:,:,1:]
  grad=np.zeros_like(u)
  e=r[...,:2]-q[:,:,1:,:]
  grad[...,:2]=e*weight[...,None]/np.sqrt(1+(mag(e)/20)**2)[...,None]
  vel=np.diff(r,axis=0)
  acc=np.diff(vel,axis=0)
  grad[:-1]-=.095*vel;grad[1:]+=.095*vel
  grad[:-2]+=5*acc;grad[1:-1]-=10*acc;grad[2:]+=5*acc
  g=np.cumsum(grad[:,:,::-1],axis=2)[:,:,::-1]
  g[...,2]+=.09*(u[...,2]*L-prior)
  bend=np.diff(u,axis=2)*np.array([6,45,185])[:,None]
  g[:,:,:-1]-=bend/L[:-1,None];g[:,:,1:]+=bend/L[1:,None]
  prev,v=v,unit3(u-g/(960*L[:,None]))
  v[locked]=anchor
 return v
D=solve(D)
for a,b in zip(starts,ends):
 for edge,sgn in [(a,1),(b,-1)]:
  for t in range(1,4):
   u=t/4;w=u*u*(3-2*u);f=edge+sgn*t
   D[f]=unit3(w*D[f]+(1-w)*D[edge])
   S[f]=w*S[f]+(1-w)*S[edge]
# Local updates use the old trajectory outside the key poses and fade across the context.
def gate(a,b,l,r):
 t=np.clip(np.minimum((np.arange(N)-a)/l,(b-np.arange(N))/r),0,1)
 return t*t*(3-2*t)
wave=gate(36,64,9,8);lower=gate(62,94,8,9);offer=gate(107,138,11,9)
bow=gate(198,226,6,10)+gate(244,278,10,11)
mask=np.stack([wave+lower+offer+bow,bow],1)
mask[130]=0
oldD=D.copy()
oldX=xyz(D)
# Increase target weights at keyed positions, relax the inferred hand bend and
# distribute deceleration over adjacent frames. Avoid pulling toward the longer of two F128 drawings.
focus=mask[:,:,None,None]
artWeight=weight*(1+np.where(valid[:,:,1:],1.,.2)*mask[:,:,None]*[.9,1.65,.4,2.7])
artWeight[[51,54,75,125],0,3]*=1.45
artWeight[[207,263],:,3]*=1.45
artWeight[:,:,0]*=1+mask*1.7
artWeight[[207,263],:,1]*=2.
artWeight[69:79,0,1]*=1.9
artWeight[120:128,0,1]*=1.5
artWeight[125,0,3]*=2.2
artWeight[[113,116,119],0,1]*=1.68
artWeight[128,0,3]*=.65
def hinge(v,h):
 return v*np.maximum(0,1-h/np.maximum(1e-7,mag(v)))[...,None]
limits=np.where(motion==0,np.where(np.arange(N)<63,31.,27.65),np.where(motion==1,18.9,10.4))[:,None,None]
targetAcc=np.where(motion==0,np.where(np.arange(N)<63,6.02,3.0),np.where(motion==1,2.42,1.58))[:,None,None]
def refine(v):
 prev=v
 for it in range(2850):
  u=unit3(v+min(.966,it/(it+4))*(v-prev))
  r=xyz(u)[:,:,1:]
  g0=np.zeros_like(u)
  e=r[...,:2]-q[:,:,1:,:]
  g0[...,:2]=e*artWeight[...,None]/np.sqrt(1+(mag(e)/24)**2)[...,None]
  g0+=.06*(r-oldX[:,:,1:])
  vel=np.diff(r,axis=0);acc=np.diff(vel,axis=0)
  dv=.035*vel+60*hinge(vel,limits[1:])
  g0[:-1]-=dv;g0[1:]+=dv
  da=5*acc+np.where(motion[1:-1,None,None,None]==1,106,54)*hinge(acc,targetAcc[1:-1])
  g0[:-2]+=da;g0[1:-1]-=2*da;g0[2:]+=da
  g=np.cumsum(g0[:,:,::-1],axis=2)[:,:,::-1]
  g[...,2]+=.016*(u[...,2]*L-prior)
  bend=np.diff(u,axis=2)*np.array([6,32,110])[:,None]
  g[:,:,:-1]-=bend/L[:-1,None];g[:,:,1:]+=bend/L[1:,None]
  # Bound abrupt tilt changes in the local depth component.
  vlim=np.select([motion==0,motion==1],[.084,.098],default=.050)[:,None,None]
  dz=np.diff(np.arcsin(np.clip(u[...,2],-1,1)),axis=0)
  gz=21*L*np.sign(dz)*np.maximum(0,np.abs(dz)-vlim[1:])
  damp=np.sqrt(np.maximum(.04,1-u[...,2]**2))
  g[:-1,...,2]-=gz/damp[:-1];g[1:,...,2]+=gz/damp[1:]
  prev,v=v,unit3(u-g/(14700*L[:,None]))
  v[mask==0]=oldD[mask==0]
 return v
candidate=refine(D.copy())
focus[131:138,0,0,0]*=[.66,.32,.23,.18,.16,.16,.16]
D=unit3(oldD+focus*(candidate-oldD))
D[mask==0]=oldD[mask==0]
X=xyz(D)
assert np.max(abs(mag(np.diff(X,axis=2))-L))<1e-6
print('idle/ex',abs(X[pins]-idle3).max(),abs(X[130]-ex).max())
tilt=np.degrees(np.arcsin(np.clip(D[...,2],-1,1)))
step=mag(diff(X));acc=mag(diff(diff(X)))
for i in range(6):
 ix=np.where(motion==i)[0]
 print(jp[i],[(int(ix[np.argmax(t[ix].max(axis=(1,2)))]),round(float(t[ix].max()),2)) for t in (step,acc,abs(diff(tilt)))],np.round(np.nanmean(mag(X[ix,:,:,:2]-obs[ix]),axis=(0,1)),2))


# Minimal rotation from the down axis to each bone gives a roll-free basis.
def swing(axis,v):
 h=np.cross([0.,1.,0.],axis)
 return v+np.cross(h,v)+np.cross(h,np.cross(h,v))/np.maximum(.0001,1+axis[...,1:2])
def angle(u,v):
 return np.degrees(np.arccos(np.clip((u*v).sum(-1),-1,1)))
elbow=angle(D[:,:,0],D[:,:,1])
wrist=angle(D[:,:,1],D[:,:,2])
flex=D[:,:,1]-(D[:,:,1]*D[:,:,0]).sum(-1)[...,None]*D[:,:,0]
fwd=swing(D[:,:,0],[0.,0.,1.]);right=swing(D[:,:,0],[1.,0.,0.])
plane=np.degrees(np.arctan2((flex*right).sum(-1),(flex*fwd).sum(-1)))
# Cues: edge=0, palm=+1, back=-1, signs refer to the visible surface, not anatomical pronation.
keys=[
 [(15,0),(28,0),(31,-.35),(34,-.92),(39,-1),(47,-.92),(49,-.65),(51,0),(54,1),(62,1),(70,1),(73,.92),(75,0),(80,0),(96,0)],
 [(105,0),(122,0),(125,.78),(128,1),(130,1),(135,.85),(137,.60),(141,.52),(156,.52),(159,.6),(162,.32),(165,0),(168,.4),(171,.38),(174,.24),(177,0),(189,0)],
 [(198,0),(204,0),(211,-.55),(220,-.7),(248,-.7),(255,-.58),(263,-.08),(268,0),(278,0)]]
roll=np.zeros((N,2));cue=np.full((N,2),np.nan)
for k,points in enumerate(keys):
 for s in range(2 if k==2 else 1):
  f,y=zip(*points)
  cue[list(f),s]=y
  roll[:,s]+=blur(interp(f,y),1.35)*80
roll[pins]=0
upper=np.zeros_like(roll)
for k in range(6):
 ix=np.arange(starts[k],ends[k]+1)
 for s in range(2):
  w=np.clip((elbow[:,s]-13)/22,0,1)*(motion==k)
  phi=np.radians(plane[:,s])
  # shrink unreliable bend-plane estimates toward neutral
  raw=np.degrees(np.arctan2(blur(w*np.sin(phi),2.2),blur(w*np.cos(phi)+1-w,2.2)))
  upper[ix,s]=raw[ix]*np.clip(np.minimum(ix-ix[0],ix[-1]-ix)/6,0,1)
upper[pins]=0
prevT=np.array([[float(r[n]) for n in [7,9,10]] for r in read('motion-3d/twist.csv')]).reshape(N,2,3)
oldElbow=angle(oldD[:,:,0],oldD[:,:,1])
oldPlane=np.arctan2((oldD[:,:,1]*swing(oldD[:,:,0],[1.,0.,0.])).sum(-1),(oldD[:,:,1]*swing(oldD[:,:,0],[0.,0.,1.])).sum(-1))
for k in range(6):
 idx=np.arange(starts[k],ends[k]+1)
 conf=np.clip((oldElbow-13)/22,0,1)*(motion[:,None]==k)
 val=np.degrees(np.arctan2(blur(conf*np.sin(oldPlane),2.2),blur(conf*np.cos(oldPlane)+1-conf,2.2)))
 prevT[idx,:,0]=val[idx]*np.clip(np.minimum(idx-idx[0],idx[-1]-idx)/6,0,1)[:,None]
w=mask.copy()
w[127:133,0]*=np.array([1,.75,.25,0,.25,.75])
w[pins]=0
upper=(1-w)*prevT[:,:,0]+w*blur(.35*upper+.65*prevT[:,:,0],2.6)
upper[130]=prevT[130,:,0]
upper[107:130,0]=.72*prevT[107:130,0,0]+.28*upper[107:130,0]
roll+=w*(blur(roll,1.95)-roll)
# Carry the upper material frame across the elbow with the shortest rotation.
def rotate_to(v,a,b):
 h=np.cross(a,b)
 return v+np.cross(h,v)+np.cross(h,np.cross(h,v))/np.maximum(1e-4,1+(a*b).sum(-1,keepdims=True))
refU=fwd*np.cos(np.radians(upper[...,None]))+right*np.sin(np.radians(upper[...,None]))
refF=rotate_to(refU,D[:,:,0],D[:,:,1])
zF=swing(D[:,:,1],[0.,0.,1.]);xF=swing(D[:,:,1],[1.,0.,0.])
# A zero-roll local forearm basis may be singular near an upward pointing forearm.
baseAngle=np.degrees(np.arctan2((refF*xF).sum(-1),(refF*zF).sum(-1)))
absolute=roll*np.array([-1.,1.])
spin=(absolute-baseAngle+180)%360-180
print("range",D[:,:,1,1].min(),spin.min(),spin.max(),np.max(abs(diff(spin))))
normal=zF*np.cos(np.radians(absolute[...,None]))+xF*np.sin(np.radians(absolute[...,None]))
assert np.max(abs((normal*D[:,:,1]).sum(-1)))<1e-6
assert np.allclose(refF*np.cos(np.radians(spin[...,None]))+np.cross(D[:,:,1],refF)*np.sin(np.radians(spin[...,None])),normal)

turn=angle(D,np.roll(D,1,axis=0));turn[0]=0
for k in range(6):
 ix=np.where(motion==k)[0]
 print(jp[k],[(int(ix[np.argmax(np.abs(t[ix]).reshape(len(ix),-1).max(axis=1))]),round(float(abs(t[ix]).max()),2))for t in [upper,diff(upper),diff(roll),diff(spin),turn,wrist,elbow]])

assert abs(X[pins]-idle3).max()<.001 and abs(X[130]-ex).max()<.001
assert turn.max()<45 and mag(diff(X)).max()<60 and abs(diff(spin)).max()<60
def fmt(v):return '' if not np.isfinite(v) else round(float(v),5)
def frow(a):return [fmt(v) for v in a]
header=['F','動作','動作秒','本人側']
pos=[header+['参照','関節','X','Y','肩基準Z','前コマ移動3D','二階差分3D','投影長','前後傾斜','方向変化','方向X','方向Y','方向Z']]
rots=[header+['肘屈曲','手首折れ角','肘平面生値','推定上腕ひねり','掌向き手動値','平滑掌目安','推定前腕相対ひねり','上腕ひねり差','前腕ひねり差','上腕基準X','上腕基準Y','上腕基準Z','前腕基準X','前腕基準Y','前腕基準Z']]
artrows=[header+['原画','範囲','関節','絵X','絵Y','投影X','投影Y','差px']]
errs=np.full((N,2,5),np.nan)
for i,ls in refs.items():
 errors=[]
 for label,p in ls:
  g=seq[i,label][1];a=get(g)
  if i==130:a=np.array([row[3:5] for row in read('bones-169/joints.csv') if row[0]==('説明02' if label=='説明02' else '追加0833')],float).reshape(2,5,2)
  if i in [59,62]:a[0,2:]=obs[i,0,2:]
  e=mag(X[i,:,:,:2]-a);errors.append(e)
  for s in range(2):
   for j in range(5):
    artrows.append(key(i)+[sideNames[s],label,g[0][8],names[j]]+frow([*a[s,j],*X[i,s,j,:2],e[s,j]]))
 count=np.isfinite(errors).sum(axis=0)
 errs[i]=np.nansum(errors,axis=0)/np.where(count,count,np.nan)
save('art',artrows)
dUp=diff(upper);dSpin=diff(spin)
for i in range(N):
 for s in range(2):
  pre=key(i)+[sideNames[s]]
  for j in range(5):
   vals=([mag(D[i,s,j-1,:2])*L[j-1],tilt[i,s,j-1],turn[i,s,j-1],*D[i,s,j-1]] if j else [np.nan]*6)
   pos.append(pre+[scope[i],names[j]]+frow([*X[i,s,j],step[i,s,j],acc[i,s,j],*vals]))
  rots.append(pre+frow([elbow[i,s],wrist[i,s],plane[i,s] if elbow[i,s]>13 else np.nan,upper[i,s],cue[i,s],roll[i,s],spin[i,s],dUp[i,s],dSpin[i,s],*refU[i,s],*normal[i,s]]))
save('motion',pos);save('twist',rots)
metrics={'3D移動':step,'二階差分':acc,'傾斜変化':abs(diff(tilt)),'方向変化':turn,'上腕ひねり変化':abs(dUp),'前腕ひねり変化':abs(dSpin),'投影差':errs,'掌向き変化':abs(diff(roll))}
peak=[header+['指標','部位終点','値']]
summary=[['動作','コマ','肩肘参照時点','手首参照時点','肩差','肘差','手首差','指先差','移動最大','傾斜変化最大','上腕ひねり変化最大','前腕ひねり変化最大']]
for k in range(6):
 ix=np.where(motion==k)[0]
 for title,val in metrics.items():
  tmp=val[ix];rank=np.where(np.isfinite(tmp),tmp,-1).reshape(len(ix),-1).max(1)
  for f in ix[np.argsort(-rank)[:5]]:
   ids=np.unravel_index(np.nanargmax(val[f]),val[f].shape)
   peak.append(key(f)+[sideNames[ids[0]],title,names[ids[1]+(val.shape[2]==4)] if len(ids)>1 else '',fmt(val[f][ids])])
 summary.append([jp[k],len(ix),*[int(np.isfinite(errs[ix,0,j]).sum()) for j in [1,2]],*frow([*np.nanmean(errs[ix][:,:,[0,1,2,4]],axis=(0,1)),step[ix].max(),abs(diff(tilt)[ix]).max(),abs(dUp[ix]).max(),abs(dSpin[ix]).max()])])
save('summary',summary);save('peaks',peak)
cuts=[['F','from','to','step','acc','direction','upper_roll','fore_roll','near_step']]
for i in np.where(diff(motion)!=0)[0]:
 cuts.append([i,key(i-1)[1],key(i)[1],*frow([step[i].max(),acc[i].max(),turn[i].max(),abs(dUp[i]).max(),abs(dSpin[i]).max(),step[i-2:i+3].max()])])
assert np.allclose(X[-1],X[0]) and np.allclose(spin[-1],spin[0])
cuts.append([0,key(566)[1],key(0)[1],0.,fmt(step[-1].max()),0.,0.,0.,fmt(step[-2:].max())])
save('cuts',cuts)
assert len(cuts)==13 and len(pos)==5671 and len(rots)==1135 and len(artrows)==2291
print('cuts',np.array([r[3:]for r in cuts[1:]]).max(0))

cues=[['F','動作','動作秒','目視値','単独除外予測','差','区間']]
for k,points in enumerate(keys):
 for j in range(1,len(points)-1):
  f,y=points[j]
  lo,hi=points[j-1],points[j+1]
  pred=np.interp(f,[lo[0],hi[0]],[lo[1],hi[1]])
  cues.append(key(f)+[y,fmt(pred),fmt(abs(pred-y)),hi[0]-lo[0]])
save('cue-check',cues)
quality=[['動作','側','部位','最小傾斜','最大傾斜','最大1コマ傾斜変化','最大変化F','投影長超過原画','投影長を測れる原画','傾斜絶対値の平均差']]
for k in range(6):
 for s in range(2):
  for j in range(4):
   ix=np.flatnonzero(motion==k)
   sec=tilt[ix,s,j]
   dt=abs(diff(tilt)[ix,s,j])
   difs=[];over=0
   for (f,l),(p,g) in seq.items():
    if motion[f]!=k:continue
    z=get(g)[s]
    if f==130:z=np.array([r[3:5] for r in read('bones-169/joints.csv') if r[0]==('説明02' if l=='説明02' else '追加0833')],float).reshape(2,5,2)[s]
    if f in [59,62] and s==0:z[2:]=obs[f,s,2:]
    size=mag(z[j+1]-z[j])
    if not np.isfinite(size):continue
    if size>L[j]:over+=1;continue
    difs.append(abs(abs(tilt[f,s,j])-np.degrees(np.arccos(size/L[j]))))
   quality.append([jp[k],sideNames[s],names[j]+'〜'+names[j+1],*frow([sec.min(),sec.max(),dt.max()]),ix[dt.argmax()],over,len(difs)+over,fmt(np.mean(difs)) if difs else ''])
save('tilt-check',quality)

# Matched comparisons for every frame and every available reference.
oldRows=read('motion-3d/motion.csv')
prevA=read('motion-3d/art.csv')
assert np.max(abs(np.array([r[6:9] for r in oldRows],float).reshape(X.shape)-oldX))<.00001
for a,b in zip(artrows[1:],prevA):
 assert [str(z) for z in a[:9]]==b[:9]
pErr=np.full_like(errs,np.nan)
for r in prevA:
 if r[-1]:
  f,s,j=int(r[0]),sideNames.index(r[3]),names.index(r[6])
  if not np.isfinite(pErr[f,s,j]):
   pErr[f,s,j]=np.mean([float(x[-1]) for x in prevA if x[0]==r[0] and x[3]==r[3] and x[6]==r[6] and x[-1]])
assert np.array_equal(np.isnan(pErr),np.isnan(errs))
assert np.array_equal(oldX[mask==0],X[mask==0])
assert abs(spin[mask==0]-prevT[:,:,2][mask==0]).max()<.00002
ranges=[(49,56),(71,77),(121,128),(204,211),(258,268)]
df=[header+['原画範囲']+[k+t for k in ['肘差','手首差','指先差','上腕傾斜','前腕傾斜','上腕ひねり','前腕ひねり','移動最大','二階差分最大','傾斜変化最大','掌変化','前腕ひねり変化'] for t in ['前','後']]]
rs=[['開始F','終了F','対象','版','肘差','手首差','指先差','最大移動','最大二階差分','最大傾斜変化','最大掌変化','最大上腕ひねり変化','最大前腕ひねり変化']]
both=[]
for x,tl,u,spn,ro,er in [(oldX,np.degrees(np.arcsin(oldD[...,2])),prevT[:,:,0],prevT[:,:,2],prevT[:,:,1],pErr),(X,tilt,upper,spin,roll,errs)]:
 stats=[mag(diff(x)).max(-1),mag(diff(diff(x))).max(-1),abs(diff(tl)).max(-1),abs(diff(ro)),abs(diff(u)),abs(diff(spn))]
 both.append(np.stack([er[:,:,1],er[:,:,2],er[:,:,4],tl[:,:,0],tl[:,:,1],u,spn,*stats[:4],stats[-1]],axis=2))
 for a,b in ranges:
  ix=slice(a,b+1);ss=slice(0,1) if a<190 else slice(0,2)
  rs.append([a,b,'R' if a<190 else 'RL','前' if x is oldX else '後',*frow([*np.nanmean(er[ix,ss][:,:,[1,2,4]],axis=(0,1)),*[v[ix,ss].max() for v in stats]])])
for i in range(N):
 for s in range(2):df.append(key(i)+[sideNames[s],scope[i],*frow(np.stack(both,axis=-1)[i,s].ravel())])
save('before-after',df);save('windows',rs)
assert len(df)==1135

import subprocess as sp
from functools import lru_cache
if len(sys.argv)<2:sys.exit(0)
@lru_cache(None)
def font(sz):return ImageFont.truetype("meiryo.ttc",sz)
def txt(x,y,t,sz=19,c='#152d46'):
 draw.text((x,y),str(t),font=font(sz),fill=c,anchor='lm')
def curve(pts,col,w):
 draw.line([tuple(x)for x in pts],fill=col,width=w)
def point(pt,r,col):
 x,y=pt
 draw.ellipse((x-r,y-r,x+r,y+r),fill=col,outline='white',width=1)
@lru_cache(5)
def artpic(f):
 if f<0:return norm(idle,0)
 label,p=min(refs[f],key=lambda z:['全身','胸上','顔'].index(seq[f,z[0]][1][0][8]))
 return norm(p,phase(f))
W,H=1584,756
pipe=sp.Popen([sys.argv[1],'-loglevel','error','-y','-f','rawvideo','-s',f'{W}x{H}','-r','30','-pix_fmt','rgb24','-i','-','-an','-c:v','libx264','-threads','4','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'motion.mp4')],stdin=sp.PIPE)
priorRot=read('motion-3d/twist.csv')
card=[]
for i in range(N):
 k=motion[i];f=-1 if k<0 else min([x for x in refs if phase(x)==k],key=lambda x:abs(x-i))
 page=Image.new('RGB',(W,H),'#e8eff4');draw=ImageDraw.Draw(page)
 draw.rectangle((0,0,W,73),fill='#122844')
 txt(22,36,'凪   調整後   /     '+key(i)[1]+('    %.3f 秒'%key(i)[2] if k>=0 else ''),27,'white')
 txt(755,36,'F%03d   /  566       通し %.3f 秒'%(i,i/30),20,'white')
 txt(1160,36,'青緑  本人右腕     橙  本人左腕',20,'white')
 txt(24,106,('待機原画' if f<0 else '原画 F%d   %s  %s'%(f,scope[f],('同時刻' if i==f else '最寄り'))))
 pic=Image.fromarray(artpic(f)[:652,:,::-1]).resize((510,520),Image.Resampling.LANCZOS)
 page.paste(pic,(12,132))
 for v,(label,mat) in enumerate([('正面',[[1,0],[0,1],[0,0]]),('真横   ← 手前',[[0,0],[0,1],[-1,0]]),('真上   ↓ 手前',[[1,0],[0,0],[0,1]])]):
  x=535+350*v
  txt(x+7,106,label)
  draw.rectangle((x,132,x+337,651),fill='white')
  center=np.array([x+[215,258,215][v], [296,296,302][v]])
  scale=.68
  for offset in np.arange(-8,10)*50*scale:
   u,y=center+offset
   if x<u<x+337:curve([(u,132),(u,651)],'#e2ecf0',1)
   if 132<y<651:curve([(x,y),(x+337,y)],'#e2ecf0',1)
  def trans(a):return (a-[320,266,0])@mat*scale+center
  line=trans(X[i])
  if v!=1:curve(line[:,0],'#263950',4)
  before=trans(oldX[i])
  for s,p0 in enumerate(before):
   curve(p0,'#96a4b1',4)
   for j,col in enumerate([slice(13,16),slice(16,19)]):
    mid=oldX[i,s,j:j+2].mean(0)
    ax=np.array(priorRot[2*i+s][col],float)
    curve(trans(np.array([mid,mid+ax*25])),'#96a4b1',3)
  for s,col in [(1,'#d26819'),(0,'#00887f')]:
   pts=line[s]
   assert pts[:,0].min()>x+5 and pts[:,0].max()<x+332 and pts[:,1].min()>137 and pts[:,1].max()<646
   curve(pts,col,5)
   for j,axis in enumerate([refU[i,s],normal[i,s]]):
    mid=X[i,s,j:j+2].mean(0)
    uv=trans(np.array([mid,mid+axis*25]))
    curve(uv,'#7433a6',4);point(uv[1],3,'#7433a6')
   for pt in pts:point(pt,5,col)
   if v==0 and i in refs:
    for pt in obs[i,s]:
     if not np.isfinite(pt).all() or pins[i]:continue
     u,y=(pt-[320,266])*scale+center
     draw.ellipse((u-7,y-7,u+7,y+7),outline='#233958',width=2)
 txt(20,686,'正面の輪   同時刻の推定目標     /     紫   軸回りの推定方向',17)
 txt(20,725,'灰線は修正前。肩が奥行き 0、手前が正。',17)
 for s in range(2):
  txt(550,686+39*s,('%s    肘 Z  %+6.1f    手首 Z  %+6.1f    傾斜  %+5.1f° / %+5.1f°     ひねり  %+5.1f° / %+5.1f°'%('右左'[s],X[i,s,1,2],X[i,s,2,2],*tilt[i,s,:2],upper[i,s],spin[i,s])),18)
 pipe.stdin.write(page.tobytes())
 if i in [54,74,124,125,130,207,225,263,331,430,517]:
  page.save(out/f'F{i:03}.png')
  if i not in [74,124,125,207,263]:card.append(page.resize((792,378),Image.Resampling.LANCZOS))
pipe.stdin.close();assert pipe.wait()==0
sheet=Image.new('RGB',(1584,1134))
for i,c in enumerate(card):sheet.paste(c,(i%2*792,i//2*378))
sheet.save(out/'six.png')
cap=cv.VideoCapture(str(out/'motion.mp4'))
assert cap.get(cv.CAP_PROP_FPS)==30
assert sum(cap.read()[0] for i in range(N+1))==N
print('verified 567')
