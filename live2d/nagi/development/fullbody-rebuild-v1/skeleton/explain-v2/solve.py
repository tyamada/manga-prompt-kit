import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measure import *
from mathutils import Matrix,Vector,Quaternion
from collections import defaultdict
T=85;locks=[0,25,84];times=np.arange(T);angle=[90,45,0,-45,-90]
records=read(D/'observed.csv')
def weight(f):
 t=min(1,max(0,f/25),max(0,(84-f)/30))
 return t*t*(3-2*t)
face=np.array([weight(f) for f in times])
def delta(k,f,a):
 return np.array(src['delta'].get(k,[0.,0.]))*(face[f] if a==0 else 0.)
def curve(fs,values,penalty):
 # Minimum acceleration spline on 30 Hz samples, with both ends at rest.
 H=np.diff(np.eye(T),2,axis=0)
 H[23:26]*=1.26
 H[30:37]*=1.25
 G=penalty*H.T@H
 b=np.zeros((T,values.shape[1]))
 for index,(f,v) in enumerate(zip(fs,values)):
  w=(.39 if index==8 else .61) if f==23 else 1./fs.count(f);G[f,f]+=w;b[f]+=w*v
 G[1,1]+=7*penalty;G[-2,-2]+=7*penalty
 b[1]+=7*penalty*values[0];b[-2]+=7*penalty*values[-1]
 for i in locks:G[i]=np.eye(T)[i];b[i]=values[fs.index(i)]
 return np.linalg.solve(G,b)
def fit():
 readings=defaultdict(list);frames=[];targets=[]
 for r in records:
  if int(r['angle'])!=-45:readings[r['id'],r['joint']].append(r)
 for o in obs:
  f=int(o['frame']);id=o['id'];frames.append(f)
  if f in locks:targets.append(fixed[int(f==25)]);continue
  pose={}
  for k in K:
   init=arm[id].get(k,(1-face[f])*fixed[0][k]+face[f]*fixed[1][k])
   H=np.eye(3)*(2 if k.endswith('.R') else 1.4);b=np.zeros(3)
   for r in readings[id,k]:
    a=int(r['angle']);t=math.radians(a)
    J=np.array([[-math.cos(t),0,math.sin(t)],[0,-1,0]])
    d=np.array([float(r['x']),float(r['y'])])-proj(init,a)-delta(k,f,a)
    w=min(1,8/max(1,norm(d)))*dict(front=2,region=.42,patch=.55)[r['method']]
    H+=w*J.T@J;b+=w*J.T@d
   pose[k]=init+np.linalg.solve(H,b)
  targets.append(pose)
 P={}
 for k in K:
  n=N[k];parent=n['parent'];anchor=fixed[0][k]
  if parent is None:P[k]=np.zeros((T,3));continue
  L=n['lengthCm']*S
  name=k.split('.')[0]
  if name in ('pelvis','ankle','hip','toe','foot','knee','ballFloor','heelFloor'):
   P[k]=np.tile(anchor,(T,1))
  elif name=='pronation':
   P[k]=P[parent]+unit(P['wrist'+k[-2:]]-P[parent])*L
  elif name in ('lumbar','chest','neck','head','girdle','shoulder','elbow','wrist','palm') or n['group']=='finger':
   right=k.endswith('.R');lam=1.25 if right else 12
   target=np.array([q[k] for q in targets])
   rel=np.array([q[k]-q[parent] for q in targets])
   a=curve(frames,target,lam)-P[parent]
   b=curve(frames,rel,lam)
   w=.76 if name in ('elbow','wrist','shoulder') else .08 if n['group']=='finger' else .35
   P[k]=P[parent]+unit(a*w+b*(1-w))*L
  else:P[k]=P[parent]+anchor-fixed[0][parent]
  for f in locks:P[k][f]=fixed[int(f==25)][k]
 return P
# Refine the whole trajectory, not separate poses. Variables are link direction
# increments and three rigid hand rotations. All coordinates here use 930 units.
def minimize(fun,x,n=540):
 hist=[];val,g=fun(x)
 dot=lambda a,b:float((a*b).sum())
 for it in range(n):
  d=g.copy();alpha=[]
  for s,y,rho in hist[::-1]:
   a=rho*dot(s,d);alpha.append(a);d-=a*y
  d*=1/max(1e-8,rho*dot(y,y)) if hist else .005
  for (s,y,rho),a in zip(hist,alpha[::-1]):d+=s*(a-rho*dot(y,d))
  step=1
  while step>1e-8:
   v,h=fun(x-step*d)
   if v<=val-step*.0001*dot(d,g):break
   step*=.5
  if step<=1e-8:break
  s=-step*d;y=h-g
  if dot(s,y)>1e-10:hist=(hist+[(s,y,1/dot(s,y))])[-12:]
  x=x+s;val,g=v,h
 return x
def refine(P,side):
 right=side=='.R'
 keys=[k+side for k in ('girdle','shoulder','elbow','wrist','palm')]+[k for k in K if k.endswith(side) and N[k]['group']=='finger']
 root=P['clavicle'+side][:,None]
 old=np.stack([P[k] for k in keys],1)
 dirs=np.diff(np.concatenate([root,old[:,:4]],axis=1),axis=1)
 lens=norm(dirs)[...,None];offset=old[:,4:]-old[:,3:4]
 factors=np.ones(T)
 if right:
  factors=np.interp(times,[13,16,19,22,25,27,30,32,36,37,40,44],[0,.2,1,1,1,1,.5,1,1,1,.3,0])
 else:factors[locks]=0
 factors[locks]=0
 records2=[r for r in records if r['joint'] in keys and (int(r['angle'])!=-45 or (not right and int(r['frame'])%2==0)) and factors[int(r['frame'])]>0]
 fi=np.array([int(r['frame']) for r in records2]);ki=np.array([keys.index(r['joint']) for r in records2])
 rad=np.radians([int(r['angle']) for r in records2]);A=np.column_stack([-np.cos(rad),np.zeros(len(fi)),np.sin(rad)])
 uv=np.array([[float(r['x']),930-float(r['y'])] for r in records2])
 W=np.array([1 if r['method']=='front' else .78 if r['method']=='region' else .65 for r in records2])
 if right:
  W[fi==23]*=0.8;W[(fi>=30)&(fi<=37)]*=1.2
 else:
  W*=.48
  W[np.abs(rad)>.9]*=.45
  W[rad==0]*=.8
  W[rad<-.1]*=1.5
 tol=np.array([float(r['width']) for r in records2])
 if right:
  W[(fi==23)&(ki==3)]*=2
  W[(fi==23)&(rad>0)&(rad<1)]*=2.
  W[(fi==37)&(ki==3)]*=1.8
 prior=np.array([1.5,1.,.65,.19,.07]+[.012]*20) if right else np.array([.8,.6,.35,.09,.035]+[.006]*20)
 if right:prior[2]=.29
 smooth=np.array([.07,.10,.11,.26,.075]+[.012]*20) if right else np.array([12,15,22,35,10]+[1.5]*20)
 bend=np.ones(T-2)
 if right:
  bend[:]=2;bend[13:22]=5;bend[22:26]=11;bend[26:40]=4
 mask=factors[:,None,None]
 def calc(x,finish=False):
  dx=x*mask
  links=dirs+dx[:,:4]
  u=unit(links);chain=root+np.cumsum(u*lens,axis=1)
  hand=offset;rot=[]
  for axis in range(3):
   j,k=(axis+1)%3,(axis+2)%3
   w=dx[:,4,axis:axis+1]/50;c=np.cos(w);s=np.sin(w)
   q=hand.copy();q[:,:,j]=c*hand[:,:,j]-s*hand[:,:,k];q[:,:,k]=s*hand[:,:,j]+c*hand[:,:,k]
   rot.append((j,k,c,s,q));hand=q
  p=np.concatenate([chain,chain[:,3:4]+hand],axis=1)
  if finish:return p
  delta=p-old;g=delta*prior[None,:,None];loss=(delta*g).sum()
  pts=p[fi,ki]
  ex=(pts*A).sum(1)-uv[:,0];ey=pts[:,1]-uv[:,1]
  r2=ex**2+ey**2
  loss+=(W*r2).sum()
  weight=W
  if not right:
   z=np.exp(-.5*r2/(tol*.84)**2)
   loss+=np.sum(W*220*(1-z))
   weight=W*(1+110*z/(tol*.84)**2)
  # Bound worst deviations even when two references disagree.
  dist=np.sqrt(r2+1e-10)
  limit=np.where(ki==3,14.7,23.0) if right else np.where(ki==3,10.5,12.8)
  penalty=np.where(fi==23,18.,3.) if right else 12.
  loss+=(penalty*np.maximum(dist-limit,0)**2).sum()
  weight=weight+penalty*np.maximum(0,1-limit/dist)
  err=ex[:,None]*A;err[:,1]=ey
  np.add.at(g,(fi,ki),weight[:,None]*err)
  acc=np.diff(p,n=2,axis=0)
  z=acc*bend[:,None,None]*smooth[None,:,None];loss+=(acc*z).sum()
  if right:
   cap=np.array([6,5,4,3.8,5]+[8.0]*20)
   factor=np.maximum(0,1-cap/np.maximum(norm(acc),1e-6))
   excess=acc*factor[...,None]
   coef=np.array([1,1,1,21,6]+[3.4]*20)[None,:,None]*np.maximum(mask[1:-1],.1)
   coef[22:26,:,0]*=6.5
   coef[28:38,:,0]*=1.7
   coef[28:38,3,0]*=5
   loss+=(coef*excess**2).sum()
   z+=coef*excess
  g[:-2]+=z;g[1:-1]-=2*z;g[2:]+=z
  smoothrot=np.diff(dx[:,4],axis=0)
  v=smoothrot*np.interp(np.arange(T-1),[15,20,25,30,35,40],[.4,.5,1.,4.,4.,1.])[:,None] if right else smoothrot*4
  loss+=(smoothrot*v).sum()
  curvature=np.diff(dx[:,4],n=2,axis=0)
  g2=curvature*(.55 if right else 6)
  loss+=(curvature*g2).sum()
  # Add rotation derivative separately, after mapping to link coordinates.
  reg=np.zeros_like(x);reg[:-1,4]-=v;reg[1:,4]+=v
  reg[:-2,4]+=g2;reg[1:-1,4]-=2*g2;reg[2:,4]+=g2
  if not right:
   start=dx[[1,83]];loss+=22*(start**2).sum();reg[[1,83]]+=22*start
  # Smooth palm plane motion as well as its centre.
  if right:
   span=p[:,keys.index('indexMCP.R')]-p[:,keys.index('littleMCP.R')]
   ds=np.diff(span,axis=0)
   v=ds*np.interp(np.arange(T-1),[13,16,19,22,25,29,30,31,33,37],[0,1.2,2.4,1.5,.9,.9,5.,3.5,.9,.4])[:,None]
   loss+=(v*ds).sum()
   for name,sign in [('indexMCP.R',1),('littleMCP.R',-1)]:
    i=keys.index(name);g[:-1,i]-=sign*v;g[1:,i]+=sign*v
  grad=np.zeros_like(x);gh=g[:,4:].copy()
  for axis in (2,1,0):
   j,k,c,s,q=rot[axis]
   grad[:,4,axis]=(gh[:,:,k]*q[:,:,j]-gh[:,:,j]*q[:,:,k]).sum(1)/50
   gh[:,:,j],gh[:,:,k]=c*gh[:,:,j]+s*gh[:,:,k],c*gh[:,:,k]-s*gh[:,:,j]
  g[:,3]+=g[:,4:].sum(1)
  r=np.cumsum(g[:,3::-1],axis=1)[:,::-1]
  grad[:,:4]=(r-u*(r*u).sum(2,keepdims=True))*lens/norm(links)[...,None]
  loss+=.006*(x*x).sum()
  return loss*.5,(grad+reg)*mask+.006*x
 sol=calc(minimize(calc,np.zeros((T,5,3))),True)
 for j,k in enumerate(keys):P[k]=sol[:,j]
 P['pronation'+side]=(P['elbow'+side]+P['wrist'+side])/2
def feet(P):
 # Rotate the foot about its two planted contacts; solve the two-link knee.
 for side,sign in [('.L',-1),('.R',1)]:
  heel=P['heelFloor'+side];axis=unit(P['ballFloor'+side]-heel)
  k='ankle'+side
  ws=np.zeros(T);bs=np.zeros(T)
  for r in records:
   if r['joint'] not in (k,'foot'+side) or int(r['angle'])==-45:continue
   f=int(r['frame']);a=int(r['angle']);c=-math.cos(math.radians(a))
   d=float(r['x'])-proj(P[r['joint']][f],a)[0]
   ws[f]+=c*c;bs[f]+=c*d
  H=np.diff(np.eye(T),2,axis=0);M=np.diag(ws+1.3)+115*H.T@H
  M[1,1]+=70;M[-2,-2]+=70
  for f in locks:M[f]=np.eye(T)[f];bs[f]=0
  dx=sign*3.25*np.tanh(sign*np.linalg.solve(M,bs)/3.25)
  angle=-dx[:,None]/(P[k][:,1:2]-heel[:,1:2])
  for part in ('foot','toe','ankle'):
   r=P[part+side]-heel
   P[part+side]=heel+r*np.cos(angle)+np.cross(axis,r)*np.sin(angle)+axis*(axis*r).sum(1,keepdims=True)*(1-np.cos(angle))
  hip=P['hip'+side];v=P[k]-hip;d=norm(v)[:,None];u=unit(v)
  knee=P['knee'+side];a=norm(knee-hip)[:,None];b=norm(knee-fixed[0][k])[:,None]
  off=(a*a-b*b+d*d)/(2*d);assert np.all(off<a)
  toward=knee-hip
  P['knee'+side]=hip+off*u+np.sqrt(a*a-off*off)*unit(toward-u*(toward*u).sum(1,keepdims=True))
def apply(P):
 for side in ('.R','.L'):refine(P,side)
 feet(P)
 for k in K:
  for f in locks:P[k][f]=fixed[int(f==25)][k]
 return P
P=apply(fit()) if __name__=='__main__' else None
def blender(v):return Vector((v[0],v[2],v[1]))
def export():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.open_mainfile(filepath=str(V/'Nagi169-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6'];guide=sc.objects['Explain_Display']
 obj.animation_data_clear();guide.animation_data_clear()
 sc.frame_start=0;sc.frame_end=84;sc.render.fps=30;sc.render.fps_base=1.
 for f in locks:sc.timeline_markers.new('Explain' if f==25 else 'Idle',frame=f)
 rest={k:obj.data.bones[k].matrix_local.to_quaternion() for k in K[1:]}
 def axes(k,i):return Matrix(poses[i]['nodes'][k]['axesBlenderXYZ']).transposed().to_quaternion()
 def hand(f,s):
  def at(k):return blender(P[k+s][f])
  y=(at('palm')-at('wrist')).normalized();z=y.cross(at('indexMCP')-at('littleMCP')).normalized()
  return Matrix([y.cross(z),y,z]).transposed().to_quaternion()
 prev={};rots=[];allq={}
 for f in range(T):
  guide['Explain']=float(face[f]);guide.keyframe_insert(data_path='["Explain"]',frame=f)
  world={};row={}
  hands={s:hand(f,s)@hand(0,s).inverted() for s in ['.R','.L']}
  for k in K[1:]:
   n=N[k];par=n['parent'];pb=obj.pose.bones[k]
   base=axes(k,0).slerp(axes(k,1),float(face[f]))
   if n['group']=='finger' or k.startswith('palm.'):
    # Roll follows the metacarpal plane, with the original rest offsets at both locks.
    q=hand(25,k[-2:])@hand(0,k[-2:]).inverted()
    base=hands[k[-2:]]@axes(k,0).slerp(q.inverted()@axes(k,1),float(face[f]))
   y=blender(P[k][f]-P[par][f]).normalized()
   world[k]=(base@Vector((0,1,0))).rotation_difference(y)@base
   if f in locks:world[k]=axes(k,int(f==25))
   q=rest[k].inverted()@(rest[par]@world[par].inverted() if par!='floor' else Quaternion())@world[k]
   q.normalize()
   if k in prev and prev[k].dot(q)<0:q.negate()
   pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q;pb.location=(0,0,0);pb.scale=(1,1,1)
   pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=k)
   row[k]=list(q);prev[k]=q.copy()
  allq[f]=row
 sc.frame_set(25);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Explain-v2.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Explain-v2.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6']
 actual={k:np.zeros((T,3)) for k in K};maxerr=0
 for f in range(T):
  sc.frame_set(f);bpy.context.view_layer.update()
  for k in K[1:]:
   v=obj.pose.bones[k].tail;actual[k][f]=np.array([v.x,v.z,v.y])*100*S
   maxerr=max(maxerr,norm(actual[k][f]-P[k][f]))
 print('reopened error px',maxerr)
 assert maxerr<.003
 return actual,allq
if __name__=='__main__':
 actual,quats=export()
 (D/'motion.json').write_text(json.dumps(dict(fps=30,frames=T,keys=locks,units='cm',nodes=N,positions={k:(v/S).round(8).tolist() for k,v in actual.items()},localWXYZ=quats),separators=(',',':')),encoding='utf8')
