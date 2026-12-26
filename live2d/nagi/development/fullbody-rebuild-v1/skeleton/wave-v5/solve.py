import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'../wave-v1'))
from measure import *
D=Path(__file__).resolve().parent
from mathutils import Matrix,Vector,Quaternion
from collections import defaultdict
T=82;locks=[0,81];poses=[v6];fixed=[rest,rest]
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/norm(v)[...,None]
def proj(v,angle):
 a=math.radians(angle);return np.array([-math.cos(a)*v[0]+math.sin(a)*v[2],930-v[1]])
def rotate(v,a,axis=0):
 i,j=(axis+1)%3,(axis+2)%3;c,s=math.cos(a),math.sin(a);w=v.copy()
 w[i],w[j]=c*v[i]-s*v[j],s*v[i]+c*v[j]
 return w
def smooth(rows,lam):
 y=np.zeros(T);ws=np.zeros(T)
 for f,v in rows:y[f]+=v;ws[f]+=1
 y=y/np.maximum(ws,1);ws=np.minimum(ws,1)
 H=np.diff(np.eye(T),2,axis=0);M=lam*H.T@H+np.diag(ws)
 for f in locks:M[f]=np.eye(T)[f];y[f]=0
 M[1,1]+=lam*4;M[-2,-2]+=lam*4
 return np.linalg.solve(M,y)
m=read(A/'measurements.csv')
# Right cuff and elbow on the normalized front contact sheet (0.4 px/px).
marks=[
(74,148,84,96),(74,148,84,96),(74,148,84,96),(73,141,84,96),(66,130,82,94),(66,130,82,94),(50,131,77,92),(50,131,77,92),(57,130,78,91),(67,123,77,86),(73,114,72,82),
(77,103,70,80),(79,97,70,78),(77,92,69,72),(78,94,70,76),(76,93,71,76),(74,96,70,76),(63,98,71,77),(53,93,74,77),(53,93,74,77),(48,70,78,75),(57,59,80,77),(74,50,81,79),
(74,47,81,78),(74,53,81,78),(75,62,81,80),(77,66,83,83),(76,70,83,85),(74,68,84,85),(74,70,84,85),(73,70,84,85),(68,69,84,85),(68,69,84,85),(59,71,84,87),
(37,80,82,90),(34,99,80,95),(30,106,80,97),(28,115,78,96),(34,126,78,96),(47,138,80,97),(66,146,84,97),(71,148,84,97),(73,148,84,97),(74,148,84,97)]
assert len(m)==len(marks)
for r,(x,y,u,v) in zip(m,marks):
 r.update(wx=300-x*2.5,wy=100+y*2.5,ex=300-u*2.5,ey=100+v*2.5)
def fit():
 P={k:np.tile(rest[k],(T,1)) for k in K}
 t=np.arange(T)
 def curve(keys):return np.interp(t,*zip(*keys))
 # Convert the 5 orthographic projections into a time-dependent quadratic objective.
 def targets(joint,weight):
  H=np.zeros((T,3,3));b=np.zeros((T,3));counts=np.zeros(T)
  for r in read(D/'observations.csv'):
   if r['joint']!=joint:continue
   f=int(r['frame']);a=math.radians(int(r['angle']))
   u=np.array([-math.cos(a),0,math.sin(a)])
   v=np.array([0,1.,0])
   wx,wy=(weight,weight) if a==0 else ((.57,.15) if abs(a)>1 else (.39,.15))
   H[f]+=wx*np.outer(u,u)+wy*np.outer(v,v)
   b[f]+=wx*u*float(r['readX'])+wy*v*(930-float(r['readY']))
   if a==0:counts[f]+=1
  for f in range(T):
   if counts[f]>1:H[f]/=counts[f];b[f]/=counts[f]
  return H,b
 Hw,bw=targets('wrist.R',14)
 He,be=targets('elbow.R',6)
 base=json.loads((D/'../wave-v4/motion.json').read_text())['positions']
 orig={k:np.array(v)*S for k,v in base.items()}
 e0,w0=orig['elbow.R'],orig['wrist.R']
 e,w=e0.copy(),w0.copy()
 a=orig['shoulder.R'];P['girdle.R']=orig['girdle.R'];P['shoulder.R']=a
 l,h=[N[k+'.R']['lengthCm']*S for k in ('elbow','wrist')]
 d2=np.diff(np.eye(T),2,axis=0);R=d2.T@d2
 d1=np.diff(np.eye(T),axis=0);R1=d1.T@d1
 # Regularize changes relative to v4; protect the start, F36 and the return.
 gain=np.interp(t,[0,8,13,17,24,29,31,34,36,39,41,44,46,53,55,58,61,81],
                    [0,0,.85,0,0,.9,0,.55,0,1,1,.35,0,0,.28,.4,0,0])
 # Bring the elbow toward the side seam, and use the profile wrist depth on descent.
 for r in read(D/'observations.csv'):
  f=int(r['frame']);a=int(r['angle'])
  if r['joint']=='wrist.R' and a==-90 and f in (11,13,16):
   Hw[f,2,2]+=1.25;bw[f,2]-=1.25*float(r['readX'])
  if r['joint']=='wrist.R' and a==45 and f==29:
   u=np.array([-2**-.5,0,2**-.5])
   Hw[f]+=21*np.outer(u,u);bw[f]+=21*u*float(r['readX'])
   Hw[f,1,1]+=9;bw[f,1]+=9*(930-float(r['readY']))
  if r['joint']=='elbow.R' and a==-45 and 32<=f<=34:
   u=np.array([-2**-.5,0,-2**-.5])
   He[f]+=.55*np.outer(u,u);be[f]+=.55*u*float(r['readX'])
 gain=np.convolve(gain,[.1,.2,.4,.2,.1],mode='same')
 gain[[31,46,52,53]]=0
 gain[34:47]=[.24,.11,0,.24,.55,.83,1,.98,.91,.74,.5,.23,0]
 a=orig['shoulder.R']
 for it in range(1800):
  de=e-e0;dw=w-w0
  gw=np.einsum('ijk,ik->ij',Hw,w)-bw+R@(dw*15+w*7)+R1@dw*3+dw*1.5
  ge=np.einsum('ijk,ik->ij',He,e)-be+R@(de*16+e*4)+R1@de*3+de*1.3
  u=e-a;v=w-e
  e=a+l*unit(u-.001*(ge+gw));w=e+h*unit(v-.0015*gw)
 def adjust(v,ref):
  sm=np.stack([smooth(list(enumerate(x)),1.9) for x in (v-ref).T],1)
  return unit(ref+gain[:,None]*sm)
 E=a+l*adjust(e-a,e0-a)
 W=E+h*adjust(w-e,w0-e0)
 # Ease the lift without stretching either segment.
 for _ in range(4):
  q=np.arange(37,45)
  W[q]=E[q]+h*unit((W[q-1]+2*W[q]+W[q+1])/4-E[q])
 # Fit the approach and exit together with the v4 wrist pinned at F36.
 q=np.array([33,34,35,*range(37,46)])
 L=np.eye(T)+3.5*R
 W[q]+=np.linalg.solve(L[np.ix_(q,q)],-3.5*R[q]@W)
 W[q]=E[q]+h*unit(W[q]-E[q])
 e,w=E,W
 P['elbow.R']=e;P['wrist.R']=w;P['pronation.R']=(e+w)/2
 def eased(keys,lam):return smooth(list(enumerate(curve(keys))),lam)*math.pi/180
 angle=eased([(0,0),(8,0),(16,13),(21,-14),(28,-33),(31,-25),(34,4),(36,29),(39,69),(43,127),(46,171),(48,175),(50,158),(54,112),(58,85),(64,55),(69,33),(74,3),(81,0)],81)
 twist=eased([(0,0),(15,-15),(28,-46),(32,-34),(36,6),(41,60),(46,87),(54,84),(58,54),(64,0),(72,0),(81,0)],56)
 # Lift the fingers slightly earlier, then ease into the open palm.
 bump=np.exp(-((t-39.5)/3.9)**2)*np.clip((t-36)/3,0,1)
 angle+=math.radians(1.5)*bump
 twist-=math.radians(1)*bump
 angle+=math.radians(16)*np.exp(-((t-38.5)/5.5)**2)*np.clip((t-31)/5,0,1)*np.clip((46-t)/4,0,1)
 for f in range(T):
  for k in K:
   if not k.endswith('.R') or not (k=='palm.R' or N[k]['group']=='finger'):continue
   par=N[k]['parent'];v=rest[k]-rest[par]
   fan=next((r for name,r in [('thumb',36),('index',16),('middle',0),('ring',-9),('little',-23)] if k.startswith(name)),0)
   P[k][f]=P[par][f]+rotate(rotate(v,twist[f],1),angle[f]+fan*max(0,twist[f])/90,2)
 for k in K:P[k][locks]=rest[k]
 return P
P=fit() if __name__=='__main__' else None
def blender(v):return Vector((v[0],v[2],v[1]))
def export():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.open_mainfile(filepath=str(V/'Nagi169-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6'];bpy.data.objects.remove(sc.objects['Explain_Display'],do_unlink=True)
 obj.animation_data_clear();obj.name='Nagi169_Wave_v5'
 sc.frame_start=0;sc.frame_end=81;sc.render.fps=30;sc.render.fps_base=1.
 sc.timeline_markers.clear()
 for f in [0,8,29,46,51,81]:sc.timeline_markers.new('Wave' if f not in locks else 'Idle',frame=f)
 rest={k:obj.data.bones[k].matrix_local.to_quaternion() for k in K[1:]}
 def axes(k,i):return Matrix(poses[0]['nodes'][k]['axesBlenderXYZ']).transposed().to_quaternion()
 def hand(f,s):
  def at(k):return blender(P[k+s][f])
  y=(at('palm')-at('wrist')).normalized();z=y.cross(at('indexMCP')-at('littleMCP')).normalized()
  return Matrix([y.cross(z),y,z]).transposed().to_quaternion()
 prev={};rots=[];allq={}
 for f in range(T):

  world={};row={}
  hands={s:hand(f,s)@hand(0,s).inverted() for s in ['.R','.L']}
  for k in K[1:]:
   n=N[k];par=n['parent'];pb=obj.pose.bones[k]
   base=axes(k,0)
   if n['group']=='finger' or k.startswith('palm.'):
    base=hands[k[-2:]]@axes(k,0)
   y=blender(P[k][f]-P[par][f]).normalized()
   world[k]=(base@Vector((0,1,0))).rotation_difference(y)@base
   if f in locks:world[k]=axes(k,0)
   q=rest[k].inverted()@(rest[par]@world[par].inverted() if par!='floor' else Quaternion())@world[k]
   q.normalize()
   if k in prev and prev[k].dot(q)<0:q.negate()
   pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q;pb.location=(0,0,0);pb.scale=(1,1,1)
   pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=k)
   row[k]=list(q);prev[k]=q.copy()
  allq[f]=row
 sc.frame_set(46);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Wave-v5.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Wave-v5.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Wave_v5']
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
