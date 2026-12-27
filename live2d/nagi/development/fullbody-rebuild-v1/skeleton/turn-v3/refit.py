import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parent.parent/'turn-v1'))
from measure import *
D=Path(__file__).resolve().parent
from mathutils import Matrix,Vector,Quaternion
from collections import defaultdict
T=97;locks=[0,48,96];poses=[v6];fixed=[rest,rest]
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/norm(v)[...,None]
def proj(v,angle):
 a=math.radians(angle);return np.array([-math.cos(a)*v[0]+math.sin(a)*v[2],930-v[1]])
def rotate(v,a,axis=0):
 i,j=(axis+1)%3,(axis+2)%3;c,s=math.cos(a),math.sin(a);w=v.copy()
 w[i],w[j]=c*v[i]-s*v[j],s*v[i]+c*v[j]
 return w
rows=read(A/'front.csv')
# Manual observations on width 200 (360 for full body). x right, y down.
marks=[
None,(88,115,101,101,101),(87,113,100,100,100),(85,111,98,99,99),(82,109,96,97,98),(81,105,90,93,94),
(69,102,78,85,86),(75,99,81,86,87),(76,98,80,85,86),(75,97,79,84,85),(75,97,79,84,85),(77,99,81,86,87),
(71,103,81,87,88),(84,108,94,95,97),(86,110,96,98,98),(87,112,98,99,100),(87,113,98,100,101),(88,114,101,102,102),
(93,119,107,106,106),(92,118,108,106,106),(93,119,110,107,107),(93,119,110,107,107),(96,121,112,109,109),(96,130,121,117,119),
(110,130,130,120,121),(106,129,126,118,118),(107,130,126,119,119),(108,130,126,119,119),(107,129,125,118,118),(105,127,123,116,116),
(100,132,122,118,120),(94,120,111,108,108),(93,118,109,106,106),(93,118,108,106,106),(92,118,107,106,106),(92,118,106,105,105),None]
features=['eye.R','eye.L','nose','mouth','chin']
def front(i,w):
 full=i in (7,24); close=i in (6,12,23,30)
 fac=w/(360 if full else 200)
 t,sc,ys=(2,.79,[79,79,93,106,121]) if close else ((26,.587,[85,85,97,105,115]) if full else (30,.59,[86,86,98,106,117]))
 return w/2,t*fac,sc*fac,{k:((x-100)/sc,(y-t)/sc) for k,x,y in zip(features,marks[i],ys)}
# Piecewise cubic interpolation through timing targets, explicit extrema.
keys={int(r['frame']):float(r['input']) for r in rows}
keys.update({24:-14.63,48:0})
ts=sorted(keys);X=np.zeros(T)
def slope(i):
 if i in [0,len(ts)-1] or ts[i] in (24,72):return 0
 a,b,c=ts[i-1:i+2];l=(keys[b]-keys[a])/(b-a);r=(keys[c]-keys[b])/(c-b)
 return 2*l*r/(l+r) if l*r>0 else 0
for i,(a,b) in enumerate(zip(ts,ts[1:])):
 for f in range(a,b):
  u=(f-a)/(b-a)
  X[f]=keys[a]+(keys[b]-keys[a])*u*u*(3-2*u)+(b-a)*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
def refine(Y):
 from targets import revised
 original=Y.copy()
 base=read(D/'../turn-v2/projection.csv')
 for sign in [-1,1]:
  samples=[]
  for p in base:
   f=int(p['frame']);a=int(p['angle']);k=p['joint']
   if sign*original[f]<=0 or k not in features:continue
   if (p['id'],a) in revised:
    obs=revised[p['id'],a][3].get(k)
    if obs is None:continue
    x=obs[0]
   elif p['readX']:x=float(p['readX'])
   else:continue
   samples.append((f,a,k,x,(4 if a==0 else 1)*(.5 if f in (17,64) else 1)))
  def loss(delta):
   cost=0
   for f,a,k,x,w in samples:
    yaw=original[f]+delta*(original[f]/max(sign*original))**2
    v=rest['neck']+rotate(rest[k]-rest['neck'],-math.radians(yaw),1)
    e=proj(v,a)[0]-x
    cost+=w*(e*e if abs(e)<10 else 20*abs(e)-100)
   return cost
  d=min(np.arange(-3,3.01,.05),key=loss)
  print(sign,len(samples),d,loss(0),loss(d))
  idx=sign*original>0
  Y[idx]+=d*(original[idx]/max(sign*original))**2
 return Y
def fit():
 # Fit shared yaw gain from visible features, one scale for each half turn.
 gains=[]
 for side in [-1,1]:
  def cost(g):
   loss=0
   for i,r in enumerate(rows):
    x=float(r['input'])
    if x*side<=0:continue
    for k,xy in front(i,200)[3].items():
     v=rest['neck']+rotate(rest[k]-rest['neck'],-math.radians(g*x),1)
     loss+=(proj(v,0)[0]-xy[0])**2
   return loss
  gains.append(min(np.arange(.6,3,.005),key=cost))
 print('gains',gains)
 out={k:np.tile(v,(T,1)) for k,v in rest.items()}
 turning={'head'}
 for k in K[1:]:
  if N[k]['parent'] in turning:turning.add(k)
 Y=refine(X*np.where(X<0,gains[0],gains[1]))
 for f in range(T):
  for k in turning:out[k][f]=rest['neck']+rotate(rest[k]-rest['neck'],-math.radians(Y[f]),1)
 write(D/'angles.csv',[['frame','seconds','input','estimatedYawDeg','stepDeg']]+[[i,round(i/30,3),round(X[i],5),round(Y[i],5),round(Y[i]-Y[max(i-1,0)],5)] for i in range(T)])
 return out,Y,turning
if __name__=='__main__':P,Y,turning=fit()
def blender(v):return Vector((v[0],v[2],v[1]))
def export():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.open_mainfile(filepath=str(V/'Nagi169-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6'];bpy.data.objects.remove(sc.objects['Explain_Display'],do_unlink=True)
 obj.animation_data_clear();obj.name='Nagi169_Turn_v3'
 sc.frame_start=0;sc.frame_end=96;sc.render.fps=30;sc.render.fps_base=1.
 sc.timeline_markers.clear()
 for f in [0,24,48,72,96]:sc.timeline_markers.new('Turn' if f not in locks else 'Idle',frame=f)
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
 sc.frame_set(24);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Turn-v3.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Turn-v3.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Turn_v3']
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
