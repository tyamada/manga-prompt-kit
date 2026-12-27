import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parent.parent/'shift-v1'))
from measure import *
D=Path(__file__).resolve().parent
from mathutils import Matrix,Vector,Quaternion
from collections import defaultdict
T=103;locks=[*range(5),*range(92,103)];poses=[v6];fixed=[rest,rest]
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/norm(v)[...,None]
def proj(v,angle):
 a=math.radians(angle);return np.array([-math.cos(a)*v[0]+math.sin(a)*v[2],930-v[1]])
def rotate(v,a,axis=0):
 i,j=(axis+1)%3,(axis+2)%3;c,s=math.cos(a),math.sin(a);w=v.copy()
 w[i],w[j]=c*v[i]-s*v[j],s*v[i]+c*v[j]
 return w
m=read(A/'measurements.csv')
def fit():
 out={k:np.tile(v,(T,1)) for k,v in rest.items()}
 def ease(a,b,f):
  u=np.clip((f-a)/(b-a),0,1)
  return u*u*(3-2*u)
 def track(f,r,l):
  return r*(ease(4,28,f)-ease(38,53,f))+l*(ease(53,68,f)-ease(77,92,f))
 for f in range(T):
  if f in locks: continue
  x=track(f,16,-15)
  strength=abs(x)/16
  out['pelvis'][f]=unit(rest['pelvis']+np.array([x,0,-10*strength**2]))*norm(rest['pelvis'])
  for k in K[2:]:
   par=N[k]['parent'];v=rest[k]-rest[par];name=k.split('.')[0]
   if name in ['ankle','foot','toe','heelFloor','ballFloor']:continue
   if name=='knee':
    a=out[par][f];b=rest['ankle'+k[-2:]];u=unit(b-a);d=norm(b-a)
    along=(norm(v)**2-norm(b-rest[k])**2+d*d)/(2*d)
    center=a+along*u
    radius=math.sqrt(norm(v)**2-along**2)
    side=(rest[k][0]+track(f,16.7,-9)-center[0])/radius
    ex=unit(np.cross(u,[0,0,1]))*(-1)
    ez=np.cross(u,ex)
    t=np.clip(side/ex[0],-.91,.91)
    out[k][f]=center+radius*(t*ex+math.sqrt(1-t*t)*ez)
    continue
   if name in ['lumbar','chest','neck','head']:v=rotate(v,track(f,.007,-.002),2)
   if name in ['lumbar','chest','neck','head']:v=rotate(v,.026*strength)
   blend=ease(12,28,f)-ease(38,53,f)
   if name=='girdle':
    v=rotate(v,(1 if k.endswith('.R') else -1)*.095*blend,2)
   if name in ['elbow','wrist','pronation']:
    sign=1 if k.endswith('.R') else -1
    v=rotate(v,track(f,-.004-sign*.027,.006-sign*.011),2)
    v=rotate(v,-.043*strength-(.034 if sign>0 else .009)*blend)
   lift=ease(10,17,f)-ease(17,23,f)
   if k=='girdle.R':v=rotate(v,.078*lift,2)
   if k in ['elbow.R','wrist.R','pronation.R']:v=rotate(v,-.017*lift,2)
   if k.endswith('.R') and (name=='palm' or N[k]['group']=='finger'):
    v=rotate(v,-.083*lift,2)
   left=ease(68,76,f)-ease(78,86,f)
   if k=='girdle.L':v=rotate(v,-.047*left,2)
   if k in ['elbow.L','wrist.L','pronation.L']:v=rotate(v,-.006*left,2)
   if k.endswith('.L') and (name=='palm' or N[k]['group']=='finger'):
    bend=0
    if name.startswith(('index','middle','ring','little')):
     bend=.09 if name.endswith('PIP') else .245 if name.endswith('DIP') else .38 if name.endswith('Tip') else 0
    v=rotate(v,(.10+bend)*left,2)
   out[k][f]=out[par][f]+v
 return out
P=fit() if __name__=='__main__' else None
def blender(v):return Vector((v[0],v[2],v[1]))
def export():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.open_mainfile(filepath=str(V/'Nagi169-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6'];bpy.data.objects.remove(sc.objects['Explain_Display'],do_unlink=True)
 obj.animation_data_clear();obj.name='Nagi169_Shift_v5'
 sc.frame_start=0;sc.frame_end=102;sc.render.fps=30;sc.render.fps_base=1.
 sc.timeline_markers.clear()
 for f in [0,4,28,38,53,68,77,92,102]:sc.timeline_markers.new('Shift' if f not in locks else 'Idle',frame=f)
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
 sc.frame_set(28);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Shift-v5.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Shift-v5.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Shift_v5']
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
