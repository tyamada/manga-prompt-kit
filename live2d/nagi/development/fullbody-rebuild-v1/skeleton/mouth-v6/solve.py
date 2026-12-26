import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measure import *
from mathutils import Matrix,Vector,Quaternion
from collections import defaultdict
T=63;locks=[0,*range(53,63)];poses=[v6];fixed=[rest,rest]
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/norm(v)[...,None]
def proj(v,angle):
 a=math.radians(angle);return np.array([-math.cos(a)*v[0]+math.sin(a)*v[2],930-v[1]])
def rotate(v,a,axis=0):
 i,j=(axis+1)%3,(axis+2)%3;c,s=math.cos(a),math.sin(a);w=v.copy()
 w[i],w[j]=c*v[i]-s*v[j],s*v[i]+c*v[j]
 return w
rows=read(A/'../mouth-v1/front.csv')
# Piecewise cubic interpolation through timing targets, explicit extrema.
def curve(field):
 keys={int(r['frame']):float(r[field]) for r in rows}

 ts=sorted(keys);X=np.zeros(T)
 def slope(i):
  if i in [0,len(ts)-1]:return 0
  a,b,c=ts[i-1:i+2];l=(keys[b]-keys[a])/(b-a);r=(keys[c]-keys[b])/(c-b)
  return 2*l*r/(l+r) if l*r>0 else 0
 for i,(a,b) in enumerate(zip(ts,ts[1:])):
  for f in range(a,b):
   u=(f-a)/(b-a)
   X[f]=keys[a]+(keys[b]-keys[a])*u*u*(3-2*u)+(b-a)*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
 X[-1]=keys[ts[-1]]
 return X
X=curve('input');E=curve('eye')
features=['eye.R','eye.L','mouth','chin']
# Ease the last part of the return while retaining timing constraints.
def jaw(u):return 4.5*u*(.65+.35*u*(3-2*u))
J=np.array([jaw(u) for u in X])
# Minimise squared second differences at the free frame between two art keys.
J[37]=(4*(J[36]+J[38])-J[35]-J[39])/6
assert J[36]>=J[37]>=J[38]
def fit():
 out={k:np.tile(v,(T,1)) for k,v in rest.items()}
 # Orbit the existing head anchors at fixed bone length.
 def arc(k,f,dy,dx=0):
  h=rest['head'];v=rest[k]-h
  a,b=v[0]+dx,v[1]+dy
  out[k][f]=h+np.array([a,b,math.sqrt(v@v-a*a-b*b)])
 for f,(u,e) in enumerate(zip(X,E)):
  out['chin'][f]=rest['jaw']+rotate(rest['chin']-rest['jaw'],math.radians(J[f]))
  arc('mouth',f,-1.25*u)
  for side,sign in [('.R',1),('.L',-1)]:
   arc('lipCorner'+side,f,-.8*u,sign*1.5*u)
   arc('upperLid'+side,f,-6*(1-e))
   arc('lowerLid'+side,f,4*(1-e))
 write(D/'inputs.csv',[['frame','seconds','open','eye','jawDeg','lipGapPx']]+[[f,round(f/30,3),round(u,5),round(E[f],5),round(J[f],4),round(12*u,4)] for f,u in enumerate(X)])
 return out,np.zeros(T),set()
if __name__=='__main__':P,Y,turning=fit()
def blender(v):return Vector((v[0],v[2],v[1]))
def export():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.open_mainfile(filepath=str(V/'Nagi169-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6'];bpy.data.objects.remove(sc.objects['Explain_Display'],do_unlink=True)
 obj.animation_data_clear();obj.name='Nagi169_Mouth_v6'
 sc.frame_start=0;sc.frame_end=62;sc.render.fps=30;sc.render.fps_base=1.
 sc.timeline_markers.clear()
 for f in [0,11,13,28,36,53,62]:sc.timeline_markers.new('Mouth' if f not in locks else 'Idle',frame=f)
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
   if k in turning:base=Quaternion((0,0,1),math.radians(Y[f]))@base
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
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Mouth-v6.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Mouth-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Mouth_v6']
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
