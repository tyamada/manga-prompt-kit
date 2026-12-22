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
P=fit()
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
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Explain-v1.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Explain-v1.blend'))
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
