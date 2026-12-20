from pathlib import Path
bundle=Path(__file__).resolve().parent
__file__=str(bundle.parent/'pose-fit'/'bones.py')
exec(Path(__file__).read_text(encoding='utf-8-sig').split('\ndef fmt(v)')[0])
out=bundle
oldV=v.copy()
oldTip=finger.copy()
oldLinks=links.copy()
oldX=X.copy()
oldD=D.copy()
oldBase=basePt.copy()
prevT=np.stack([upper,roll,spin],axis=-1)

oldMaterial=material.copy()
oldRoll=delta.copy()
# Rebalance F119, fixing the previous elbow track and F122 wrist.
offer=gate(111,130,6,5)
bow=gate(211,268,22,19)
mask=np.stack([offer+bow,bow],1)
# Limit changes in palm tilt and avoid pushing the rapid reach into F126-128.
def adjust(raw):
 y=raw[107:134,0].copy()
 start=y.copy()
 lengths4=L[:,None]
 targets=q[107:134,0,1:]
 weightFit=weight[107:134,0].copy()
 weightFit[:,0]=3
 weightFit[:,1]*=1.8
 weightFit[:,3]*=3
 weightFit[12,[1,3]]=[17,10]
 weightFit[122-107,[1,3]]=[23,35]
 weightFit[125-107,[1,3]]=[12,24]
 prev=y
 for it in range(1750):
  u=unit3(y+.92*(y-prev))
  pos=S[107:134,0,None]+np.cumsum(u*lengths4,axis=1)
  g=.7*(pos-oldX[107:134,0,1:])
  g[...,:2]+=weightFit[...,None]*(pos[...,:2]-targets)
  dv=np.diff(pos,axis=0)
  da=np.diff(dv,axis=0)
  dt=185*hinge(dv,19.52)
  g[:-1]-=dt;g[1:]+=dt
  dd=6*da+122*hinge(da,3.1)
  g[:-2]+=dd;g[1:-1]-=2*dd;g[2:]+=dd
  g=np.cumsum(g[:,::-1],axis=1)[:,::-1]
  dz=np.diff(np.arcsin(u[...,2]),axis=0)
  dzp=105*L*np.sign(dz)*np.maximum(0,abs(dz)-.116)
  fac=np.sqrt(np.maximum(.04,1-u[...,2]**2))
  g[:-1,:,2]-=dzp/fac[:-1];g[1:,:,2]+=dzp/fac[1:]
  g+=.65*(u-start)*lengths4
  prev,y=y,unit3(u-g/(18100*lengths4))
  y[:5]=start[:5];y[23:]=start[23:];y[:,0]=start[:,0];y[15,1]=start[15,1]
 return y
D[107:134,0]=unit3(.83*adjust(D)+.17*D[107:134,0])
# Blend the local correction back into the F122 hand target.
keep=bell(122,1.36)[:,None,None]*.94
D[:,0]=unit3((1-keep)*D[:,0]+keep*oldD[:,0])
D[mask==0]=oldD[mask==0]
# Refit elbows along the inner sleeve. Keep both front wrists fixed.
def project(z,s):
 return np.stack([(z[...,0]+z[...,2]*(1-2*s))/np.sqrt(2),z[...,1]],-1)
trials=[]
for s in range(2):
 y=oldX[240,s]
 sideSign=1-2*s
 a,b=np.diff(y[:3],axis=0)
 wristCorrection=obs[240,s,2]-y[2,:2]
 shoulderShift=np.array([0.,.94])
 aux=np.diff(meas[s],axis=0)*scale[s]
 # Scan backward elbow displacement and lateral center offset.
 dz,dx=np.meshgrid(np.arange(0,-14,-.125),np.arange(-2.5,2.6,.05)*sideSign)
 z=a[2]+dz
 x=a[0]+dx
 arm=np.stack([x,np.sqrt(L[0]**2-x*x-z*z),z],-1)
 xy=y[2,:2]-y[0,:2]+wristCorrection-shoulderShift-arm[...,:2]
 fore=np.concatenate([xy,np.sqrt(L[1]**2-mag(xy)**2)[...,None]],axis=-1)
 upperError=mag(project(arm,s)-aux[0])
 foreError=mag(project(fore,s)-aux[1])
 wristError=mag(project(arm+fore,s)-aux.sum(0))
 # Penalise displacements from the sleeve center in both drawings.
 oldE=mag(project(a,s)-aux[0]);oldW=mag(project(a+b,s)-aux.sum(0))
 center=joint(240,obs[240])[s]
 errCenter=mag(y[0,:2]+shoulderShift+arm[...,:2]-center)
 front=mag(fore[...,:2]);oblen=mag(project(fore,s))
 cost=1.7*wristError+.158*upperError**2+.5*errCenter**2+abs(oblen-mag(aux[1]))*2
 cost[(wristError>oldW-.58)|(front>=mag(b[:2]))|(oblen<=mag(project(b,s))+.10)|(errCenter>1.6)]=np.inf
 assert np.isfinite(cost).any()
 best=np.unravel_index(cost.argmin(),cost.shape)
 trials.append((float(dx[best]),float(dz[best])))
 for f in np.flatnonzero(bow):
  q0=oldD[f,s,0]*L[0]
  x,y0,z=q0
  x+=bow[f]*dx[best];z+=bow[f]*dz[best]
  arm3=np.array([x,np.sqrt(L[0]**2-x*x-z*z),z])
  D[f,s,0]=arm3/L[0]
  S[f,s,:2]+=bow[f]*shoulderShift
  shift=bow[f]*(wristCorrection-shoulderShift)
  D[f,s,1]=move_xy(oldD[f,s,1],L[1],shift+q0[:2]-arm3[:2])
  for j in [2,3]:D[f,s,j]=move_xy(oldD[f,s,j],L[j],-bow[f]*wristCorrection/2)
X=xyz(D)
assert abs(mag(np.diff(X,axis=2))-L).max()<1e-6
tilt=np.degrees(np.arcsin(np.clip(D[...,2],-1,1)))

elbow=angle(D[:,:,0],D[:,:,1])
wrist=angle(D[:,:,1],D[:,:,2])
fwd=swing(D[:,:,0],[0.,0.,1.]);right=swing(D[:,:,0],[1.,0.,0.])
plane=np.degrees(np.arctan2((D[:,:,1]*right).sum(-1),(D[:,:,1]*fwd).sum(-1)))
oldPlane2=np.degrees(np.arctan2((oldD[:,:,1]*swing(oldD[:,:,0],[1.,0.,0.])).sum(-1),(oldD[:,:,1]*swing(oldD[:,:,0],[0.,0.,1.])).sum(-1)))
upper+=mask*blur(np.clip((plane-oldPlane2+180)%360-180,-8,8)*np.clip((elbow-13)/22,0,1),2)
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

# Visible fingertips in first variant, 640 x 1024; omit ambiguous overlapping fingers.
marks={
(15,0):[(207,582),None,(199,598),None,None],
(39,0):[(247,458),(239,480),(232,485),(226,483),(219,476)],
(49,0):[(182,448),None,(157,462),None,None],
(51,0):[(125,419),None,(101,422),None,(105,413)],
(54,0):[(114,286),(81,298),(74,309),(76,321),(86,336)],
(56,0):[(164,243),(129,239),(114,246),(108,260),(107,278)],
(59,0):[(228,219),(196,191),(179,193),(168,202),(161,221)],
(62,0):[(239,225),(215,191),(197,186),(184,196),(172,214)],
(73,0):[(77,311),(41,332),(35,348),(41,362),(55,375)],
(75,0):[(44,421),None,(20,417),None,None],
(119,0):[(158,512),None,(146,535),None,None],
(122,0):[(159,489),None,(142,506),None,None],
(125,0):[(111,398),(105,446),(115,455),(128,453),(145,447)],
(128,0):[(161,336),(157,379),(163,389),(174,393),(184,395)],
(130,0):[(169,327),(165,367),(170,378),(181,384),(190,387)],
(207,0):[(242,553),None,(239,575),None,None],
(225,0):[(281,549),None,(274,572),None,None],
(263,0):[(240,565),None,(231,585),None,None],
(15,1):[(433,582),None,(441,598),None,None],
(207,1):[(397,552),None,(400,575),None,None],
(225,1):[(360,549),None,(368,572),None,None],
(255,1):[(351,555),None,(360,579),None,None],
(263,1):[(400,567),None,(407,584),None,None]}
fingerNames=['親指','人差し指','中指','薬指','小指']
fl=np.array([36,37,L[3],36,29])
palm=D[:,:,2]
across=unit3(np.cross(palm,[0,0,1]))
pitch=np.radians(np.clip(65+roll*np.where(motion[:,None]==2,.16,1.),-20,160))[...,None]
side=(across*np.cos(pitch)+np.cross(across,palm)*np.sin(pitch))*np.array([1,-1])[None,:,None]
basePt=X[:,:,2,None,:]+palm[:,:,None]*np.array([23,38,L[2],38,34])[:,None]+side[:,:,None]*np.array([13,9,0,-9,-17])[:,None]

basePt[mask==0]=oldBase[mask==0]
v=oldV.copy()
v[:,:,2]=D[:,:,3]
# Coupled root and ray fit over the thumb swing. Both bone lengths stay fixed.
idx=slice(37,65)
fixedW=oldX[idx,0,2]
A=oldBase[idx,0,0]-fixedW
B=oldTip[idx,0,0]-oldBase[idx,0,0]
r0=np.stack([A,B],axis=1)
ll=mag(r0)[...,None]
swingV=r0.copy();past=swingV
tw=np.array([10.11 if f==51 else 7.05 if f==54 else 6.65 if f in [39,49,56,59,62] else 0 for f in range(37,65)])
for _ in range(2400):
 z=unit3(swingV+.89*(swingV-past))*ll
 tip=fixedW+z.sum(1)
 g=np.zeros_like(tip)
 g[:,:2]=[3.,1.]*tw[:,None]*(tip[:,:2]-goal[idx,0,0,:2])
 dv=np.diff(tip,axis=0);dd=np.diff(dv,axis=0)
 speed=260*hinge(dv,34.08)
 accG=3*dd+140*hinge(dd,8.26)
 g[:-1]-=speed;g[1:]+=speed
 g[:-2]+=accG;g[1:-1]-=2*accG;g[2:]+=accG
 grad=g[:,None,:]+(z-r0)*np.array([.59,.23])[:,None]
 rz=np.diff(z,axis=0)
 stepG=80*hinge(rz,np.array([8.9,9.24]))
 grad[:-1]-=stepG;grad[1:]+=stepG
 past,swingV=swingV,unit3(z-grad/7200)*ll
 swingV[:3]=r0[:3];swingV[-3:]=r0[-3:]
basePt[idx,0,0]=fixedW+swingV[:,0,0:3]
v[idx,0,0]=unit3(swingV[:,1])
# Maintain the direction of the thumb at F130; share rotation over the reach.
idx=slice(110,134)
u0=oldV[idx,0,0]
u=u0.copy()
last=u.copy()
anchorPt=basePt[idx,0,0]
for it in range(780):
 w=unit3(u+.89*(u-last))
 pos=anchorPt+w*fl[0]
 g= .42*(w-u0)*fl[0]
 g[:,:2]+=.199*wt[idx,0,0]*(pos[:,:2]-goal[idx,0,0,:2])
 dv=np.diff(pos,axis=0);dd=np.diff(dv,axis=0)
 dp=48*hinge(dv,24.41)
 da=1.4*dd+9*hinge(dd,8.8)
 g[:-1]-=dp;g[1:]+=dp
 g[:-2]+=da;g[1:-1]-=2*da;g[2:]+=da
 angleGrad=75*hinge(np.diff(w,axis=0),.286)*fl[0]
 g[:-1]-=angleGrad;g[1:]+=angleGrad
 last,u=u,unit3(w-g/(780*fl[0]))
 u[:3]=u0[:3];u[20:]=u0[20:]
v[idx,0,0]=u
nPalm=unit3(np.cross(side,palm))*np.array([1,-1])[None,:,None]
bendAxis=rotate_to(nPalm[:,:,None],palm[:,:,None],v)
# Estimate axial roll from facing, fan and curl cues. Handedness is mirrored.
# Axes and normals in screen XYZ, right-hand rule around each digit.
acrossRay=np.clip((side[:,:,None]*v).sum(-1),-1,1)
restSpread=acrossRay[0]
facing=roll[:,:,None]/80
torsion=blur(facing*[17,-5,-1,4,9]+(acrossRay-restSpread)*[18,9,7,10,13]+flexion*[.21,.11,.05,-.12,-.19],1.28)
torsion*=np.array([1,-1])[None,:,None]
fade=sum(gate(a,b,6,6) for a,b in zip(starts,ends))
torsion*=fade[:,None,None]
torsion[pins]=0
def axial(n,axis,deg):
 t=np.radians(deg)[...,None]
 return n*np.cos(t)+np.cross(axis,n)*np.sin(t)
# Transport the palm normal through each joint. Each segment owns a separate
# incremental twist; bend around its parent's rotated frame.
restAxis=rotate_to(nPalm[:,:,None],palm[:,:,None],v)
handSign=np.array([1,-1])[None,:,None]
curl=flexion*handSign
delta=np.stack([.71*torsion-.03*curl,.21*torsion+.09*curl,.08*torsion-.06*curl],-1)
delta[:,:,0,1]+=delta[:,:,0,2];delta[:,:,0,2]=0
# The distal response lags the proximal cue. Preserve the non-moving ends.
for h in [1,2]:
 delta[...,h]=(.66*delta[...,h]+.34*np.roll(delta[...,h],h,axis=0))*fade[:,None,None]
delta[pins]=0
def articulated(gain):
 directions=[];normals=[]
 ray=v;n=restAxis
 for h in range(3):
  t=theta[...,h] if h==0 else (theta[...,h]-theta[...,h-1])*gain
  t=t[...,None]
  nxt=ray*np.cos(t)+n*np.sin(t)
  n=axial(rotate_to(n,ray,nxt),nxt,delta[...,h])
  ray=nxt
  directions.append(ray);normals.append(n)
 dirs=np.stack(directions,-2)
 chord=(dirs*lengths[...,None]).sum(-2)
 return dirs,np.stack(normals,-2),chord
# Solve for the previous fingertip distance, then aim the chord at the target.
dist=mag((np.cos(theta)*lengths).sum(-1)[...,None])
lo=np.full_like(dist,.96);hi=np.full_like(dist,1.04)
for _ in range(22):
 gain=(lo+hi)/2
 _,_,chord=articulated(gain)
 tooLong=mag(chord)>dist
 lo=np.where(tooLong,gain,lo);hi=np.where(tooLong,hi,gain)
dirs,normals,chord=articulated(gain)
aim=unit3(chord)[...,None,:]
axes3=rotate_to(dirs,aim,v[...,None,:])
material=rotate_to(normals,aim,v[...,None,:])
links=basePt[...,None,:]+np.cumsum(lengths[...,None]*axes3,axis=3)
finger=links[:,:,:,-1]
assert mag(finger-basePt-dist[...,None]*v).max()<1e-6
# Visual labels are surface classes, not measured angles. +1 = nail visible,
# -1 = inner surface visible on a spread finger. No label for an occluded tip.
cues3={39:(1,'0123'),49:(1,'012'),51:(1,'012'),54:(-1,'01234'),
 56:(-1,'01234'),59:(-1,'01234'),62:(-1,'01234'),73:(-1,'1234'),
 119:(1,'0'),122:(1,'0'),125:(-1,'012'),130:(-1,'012')}
held={39,56,62,119,130}
# Only correct low-confidence orientations. Rotate the distal surface
# about its own axis, holding the fingertip projection invariant.
def correct(markers):
 correction=np.zeros_like(delta)
 for f,(sign,fingers3) in markers.items():
  for digit in fingers3:
   j=int(digit);h=1 if j==0 else 2
   q=f,0,j,h
   normal0=material[q];z0=sign*normal0[2]
   if z0>=.30:continue
   options=np.arange(-12,12.01,.25)
   nz=axial(normal0,axes3[q],options)[:,2]*sign
   amount=options[np.argmin(np.maximum(.30-nz,0)**2+.000045*options**2)]
   correction[:,0,j,h]+=amount*bell(f,2.7)
 return np.clip(correction,-14,14)*fade[:,None,None,None]
beforeSurface=material.copy()
extra=correct({k:val for k,val in cues3.items() if k not in held})
delta+=extra
material=axial(material,axes3,extra)
material[:,:,0,2]=rotate_to(material[:,:,0,1],axes3[:,:,0,1],axes3[:,:,0,2]) # zero-length placeholder after thumb tip
# Calibrate the nail-side reference separately from the rest joint transforms.
# A mirrored digit's dorsal axis reflects but its rotation changes sign.
bind=np.zeros((2,5))
for j in range(5):
 h=1 if j==0 else 2
 a=axes3[0,1,j,h]
 rightAxis=axes3[0,0,j,h]*[-1,1,1]
 target=rotate_to(material[0,0,j,h]*[-1,1,1],rightAxis,a)
 n=material[0,1,j,h]
 bind[1,j]=np.degrees(np.arctan2(np.dot(np.cross(n,target),a),np.dot(n,target)))
# Apply the same fixed offset to each transported reference of a chain.
frame0=material.copy()
material=axial(material,axes3,bind[None,:,:,None])
# Independently recover each joint angle from actual exported axes.
src=rotate_to(restAxis,unit3(chord),v)
ray=rotate_to(v,unit3(chord),v)
src=axial(src,ray,bind[None,:,:])
for h in range(3):
 nxt=axes3[...,h,:]
 ref=rotate_to(src,ray,nxt)
 src=material[...,h,:];ray=nxt
 found=np.degrees(np.arctan2((np.cross(ref,src)*ray).sum(-1),(ref*src).sum(-1)))
 assert abs(found-delta[...,h]).max()<1e-6
assert abs(mag(material)-1).max()<1e-6
assert abs((material*axes3).sum(-1)).max()<1e-6
assert abs(mag(np.diff(np.concatenate([basePt[...,None,:],links],axis=3),axis=3))-lengths).max()<1e-6
assert abs(links[pins]-oldLinks[pins]).max()<1e-6
X[:,:,4]=finger[:,:,2]
X[mask==0]=oldX[mask==0]
assert mag(finger[:,:,2]-X[:,:,4]).max()<1e-6
step=mag(diff(X));acc=mag(diff(diff(X)))
assert np.max(abs(finger[pins]-finger[0]))<1e-6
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
   vals=([mag(X[i,s,j,:2]-X[i,s,j-1,:2]),tilt[i,s,j-1],turn[i,s,j-1],*D[i,s,j-1]] if j else [np.nan]*6)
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
oldRows=read('pose-fit/motion.csv')
prevA=read('pose-fit/art.csv')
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
ranges=[(49,56),(71,77),(119,128),(122,122),(198,278)]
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

digits=[header+['指','根X','根Y','根Z','先X','先Y','先Z','傾斜','方向変化','移動','二階差分','原画','絵X','絵Y','差','開き初期差']]
vturn=angle(v,np.roll(v,1,0))
fs=mag(diff(finger));fa=mag(diff(diff(finger)))
for i in range(N):
 for s in range(2):
  for j in range(5):
   pt=marks.get((i,s),[None]*5)[j]
   data=[refs[i][0][0],*pt,*frow([mag(y[i,s,j,:2]-pt) for y in [finger,basePt+tangent*fl[:,None]]])] if pt else ['']*5
   digits.append(key(i)+[sideNames[s],fingerNames[j]]+frow([*basePt[i,s,j],*finger[i,s,j],np.degrees(np.arcsin(v[i,s,j,2])),vturn[i,s,j],fs[i,s,j],fa[i,s,j]])+data)
save('fingers',digits)
print('digits',[(np.unravel_index(a.argmax(),a.shape),a.max()) for a in (fs,fa,vturn)])
checks=[header+['原画','袖X','袖Y','中心推定X','中心推定Y','修正前中心差','修正後中心差','袖との差','中心推定の投影長']]
for f in sorted(bowids):
 for label,p in refs[f]:
  a=get(seq[f,label][1]);c=joint(f,a)
  for s in range(2):
   checks.append(key(f)+[sideNames[s],label]+frow([*a[s,1],*c[s],mag(c[s]-oldX[f,s,1,:2]),mag(c[s]-X[f,s,1,:2]),mag(a[s,1]-X[f,s,1,:2]),mag(c[s]-a[s,0])]))
save('bow-center',checks)
print('bow mean',np.mean(np.array([r[-4:]for r in checks[1:]]),0))

# Record the ambiguity of shortening, including impossible projections, for every variant.
details=[header+['原画','部位','投影長','骨長','原画傾斜絶対値','推定傾斜','絶対値差','判定']]
for (f,label),(p,g) in seq.items():
 for s in range(2):
  a=np.array([[float(t) if t!='' else np.nan for t in r[7:9]]for r in artrows[1:] if r[0]==f and r[4]==label and r[3]==sideNames[s]])
  for j,length in enumerate(mag(np.diff(a,axis=0))):
   t=np.degrees(np.arccos(length/L[j])) if length<=L[j] else np.nan
   details.append(key(f)+[sideNames[s],label,names[j]+'〜'+names[j+1]]+frow([length,L[j],t,tilt[f,s,j],abs(t-abs(tilt[f,s,j]))])+['不可視' if not np.isfinite(length) else '投影長超過' if length>L[j] else '短縮から推定'])
save('tilt-art',details)
assert len(details)==1833 and len(digits)==5671
assert np.max(abs(diff(finger)[np.where(diff(motion)!=0)]))<1e-6

phRows=[header+['指','節','節長','X','Y','Z','屈曲','傾斜','前コマ方向差','移動','二階差分']]
rotStep=angle(axes3,np.roll(axes3,1,axis=0))
lv=mag(diff(links));la=mag(diff(diff(links)))
for f in range(N):
 for s in range(2):
  for j in range(5):
   for h in range(2 if j==0 else 3):
    k=(f,s,j,h)
    phRows.append(key(f)+[sideNames[s],fingerNames[j],h+1]+frow([lengths[j,h],*links[k],angle(axes3[k],palm[f,s] if h==0 else axes3[f,s,j,h-1]),np.degrees(np.arcsin(axes3[k][2])),rotStep[k],lv[k],la[k]]))
save('segments',phRows)
assert len(phRows)==15877 and np.max(lv[np.where(diff(motion)!=0)])<1e-6
oldFinger=np.array([r[8:11]for r in read('pose-fit/fingers.csv')],float).reshape(finger.shape)
assert abs(oldFinger[pins]-finger[pins]).max()<.00001
for m in [vturn,fs,fa,rotStep,lv,la]:
 print(float(m.max()),int(np.argmax(m.reshape(N,-1).max(1))))
ob=[['本人側','部位','絵X','絵Y','旧X','旧Y','新X','新Y','旧差','新差','旧Z','新Z']]
for s in range(2):
 for j in [1,2]:
  pts=[]
  for Y in [oldX,X]:
   dx,dy,dz=Y[240,s,j]-Y[240,s,0]
   pts.append(meas[s,0]+np.array([(dx+dz*(1-2*s))/np.sqrt(2),dy])/scale[s])
  ob.append([sideNames[s],names[j]]+frow([*meas[s,j],*pts[0],*pts[1],*[mag(p-meas[s,j])*scale[s] for p in pts],oldX[240,s,j,2],X[240,s,j,2]]))
save('oblique',ob)

digitStats=[header+['指','方向差前','方向差後','移動前','移動後','二階差分前','二階差分後','目視点差前','目視点差後']]
for a,b in zip(read('pose-fit/fingers.csv'),digits[1:]):
 assert a[:5]==list(map(str,b[:5])) and a[15:18]==list(map(str,b[15:18]))
 digitStats.append(b[:5]+[r[h] for h in [12,13,14,18] for r in [a,b]])
save('digit-check',digitStats)

rdata=[header+['指','節','掌目安','横方向成分','軸回転','前コマ回転差','面方向X','面方向Y','面方向Z','面方向変化','回転による節端移動','連鎖回転和','基準補正角','補正前基準X','補正前基準Y','補正前基準Z']]
beforeAxis=v[...,None,:]*np.cos(theta[...,None])+restAxis[...,None,:]*np.sin(theta[...,None])
noRoll=basePt[...,None,:]+np.cumsum(lengths[...,None]*beforeAxis,axis=3)
dtwist=diff(delta)
dmat=angle(material,np.roll(material,1,axis=0))
for f in range(N):
 for s in range(2):
  for j in range(5):
   for h in range(2 if j==0 else 3):
    k=f,s,j,h
    rdata.append(key(f)+[sideNames[s],fingerNames[j],h+1]+frow([roll[f,s],acrossRay[f,s,j],delta[k],dtwist[k],*material[k],dmat[k],mag(links[k]-noRoll[k]),sum(delta[f,s,j,:h+1]),bind[s,j],*frame0[k]]))
save('finger-roll',rdata)
assert len(rdata)==15877
assert abs(diff(material)[np.where(diff(motion)!=0)]).max()<1e-6
print('roll bounds',delta.min(),delta.max(),abs(dtwist).max(),dmat.max(),trials)

audit3=[header+['指','参照案','目視','検査区分','面Z前','面Z調整直前','面Z後','末節追加角','表裏一致前','表裏一致後']]
for f,(sign,digs) in cues3.items():
 for digit in digs:
  j=int(digit);idx=f,0,j,1 if j==0 else 2
  z=[a[idx][2] for a in [oldMaterial,beforeSurface,material]]
  audit3.append(key(f)+['R',fingerNames[j],refs[f][0][0],'爪' if sign==1 else '指腹','照合のみ' if f in held else '調整用']+frow([*z,extra[idx]])+[int(z[0]*sign>0),int(z[2]*sign>0)])
save('surface',audit3)
print('surface',len(audit3)-1,np.array([r[-2:] for r in audit3[1:]]).sum(0))

# Check nail visibility on the near hand in a side/oblique camera.
views=[header+['原画','指','カメラ角','基準補正角','爪側成分前','爪側成分後','手前一致前','手前一致後']]
for f,cam,kind in [(15,90,'待機側面'),(15,45,'待機斜め'),(240,45,'お礼斜め')]:
 for s in range(2):
  eye=np.array([(2*s-1)*np.sin(np.radians(cam)),0,np.cos(np.radians(cam))])
  for j in range(5):
   if (cam==90 or f==240) and j==0:continue
   if cam==45 and f==15 and j not in [0,2]:continue
   h=1 if j==0 else 2
   prev,new=[float(u[f,s,j,h]@eye) for u in (oldMaterial,material)]
   views.append(key(f)+[sideNames[s],kind,fingerNames[j],cam,*frow([bind[s,j],prev,new]),int(prev>0),int(new>0)])
save('nails',views)
print('view checks',len(views)-1,np.array([row[-2:]for row in views[1:]]).sum(0))
assert np.max(abs(basePt[pins]-oldBase[pins]))<1e-6
assert np.max(abs(delta[pins]-oldRoll[pins]))<1e-6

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
priorRot=read('pose-fit/twist.csv')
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
   curve(pts[:4],col,4)
   for j in range(5):
    path=trans(np.vstack([X[i,s,2],basePt[i,s,j],links[i,s,j]]))
    curve(path,col,2);point(path[-1],2.7,col)
    h=1 if j==0 else 2
    mid=links[i,s,j,h]
    curve(trans(np.array([mid,mid+material[i,s,j,h]*8])),'#9e3382',2)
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
 if i in [51,54,119,122,130,240,331,430,517]:
  page.save(out/f'F{i:03}.png')
  if i not in [119,122,54]:card.append(page.resize((792,378),Image.Resampling.LANCZOS))
pipe.stdin.close();assert pipe.wait()==0
sheet=Image.new('RGB',(1584,1134))
for i,c in enumerate(card):sheet.paste(c,(i%2*792,i//2*378))
sheet.save(out/'six.png')
cap=cv.VideoCapture(str(out/'motion.mp4'))
assert cap.get(cv.CAP_PROP_FPS)==30
assert sum(cap.read()[0] for i in range(N+1))==N
print('verified 567')
