import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(1,str(Path(__file__).resolve().parent.parent/'bow-v1'))
from measure import *
D=Path(__file__).resolve().parent
from mathutils import Matrix,Vector,Quaternion
from collections import defaultdict
T=81;locks=[0,80];poses=[v6];fixed=[rest,rest]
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
def series(k,center=0,lam=4):return smooth([(int(r['frame']),float(r[k])-center) for r in m],lam)
tops=series('top',lam=5);span=(series('wristL',118)+series('wristR',118))/2
wy=series('handY',473);times=np.arange(T)
ts=smooth([(int(r['frame']),math.acos(np.clip(1-max(0,float(r['top']))/389,0,1))) for r in m],10)
guide=np.interp(times,[0,6,13,24,37,45,58,65,71,80],[0,0,1,10,34,34,29,13,0,0])
pitch=smooth([(f,.37*max(0,ts[f])+.63*math.radians(guide[f])) for f in times],7)
reach=smooth([(f,np.interp(f,[0,6,13,24,37,47,58,65,70,80],[-15.58,-15.58,3,32,47,47,44,18,-15.58,-15.58])+15.58) for f in times],5)
# Broader recovery easing, less neck travel in entry and a small cuff lift.
late=np.exp(-((times-65)/8)**2)
wide=smooth(list(enumerate(pitch)),150)
pitch+=late*(wide-pitch)*.83
pitch+=np.radians(np.interp(times,[0,54,59,63,67,74,80],[0,0,.1,1.15,1.05,0,0]))*np.sin(np.clip((times-54)/20,0,1)*np.pi)
pitch=smooth(list(enumerate(pitch)),4)
wy-=5*np.exp(-((times-58)/3.7)**2)
def bell(center,width):return np.exp(-((times-center)/width)**2)
# Bring the wrists in toward the thighs and damp the return.
reach-=10*bell(31,5)+7*bell(32,2.6)+8*bell(43,6)+16*bell(54,7)+14*bell(63,6)
wy+=4*bell(31,5)+6*bell(58,4)+2*bell(65,4)
pitch+=.7*late*(smooth(list(enumerate(pitch)),480)-pitch)
late=bell(66,9)
span+=5.2*bell(66,4.0)+2*bell(30,5)
wy+=2*bell(65,4)
pitch+=np.radians(.65*bell(30,4)-.6*bell(41,5)+.86*bell(61,4)-.25*bell(65,2.9))
pitch=smooth(list(enumerate(pitch)),3)
pitch[locks]=0
# Split the two inconsistent crown heights at F65. Local cosine blend, zero outside F59..71.
def window(f,r):
 return .5+.5*np.cos(np.pi*np.minimum(1,abs(times-f)/r))
# Only change the upper chain. The wrist path and existing forearm turn are retained.
returnTilt=-.0102*window(63,5)/window(63,5)[65]



fingerCurl=smooth(list(enumerate(np.clip(-span/60,0,1))),4)
def fit():
 P={k:[] for k in K};angles=[['frame','seconds','torsoDeg','headDeg','top930','handDepth930']]
 for f in range(T):
  # The visible crown shifts towards the back of the head during flexion.
  t=max(0,pitch[f]);depth=reach[f]-15.58+14*math.exp(-((f-65)/5.8)**2)
  d=rest.copy()
  for k in K[1:]:
   p=N[k]['parent'];v=rest[k]-rest[p];name=k.split('.')[0];s=k[-2:]
   if name in ('pelvis','hip','knee','ankle','toe','foot','heelFloor','ballFloor'):continue
   if name in ('elbow','wrist','palm','pronation') or N[k]['group']=='finger':continue
   factor={'skirt':.1,'lumbar':.61,'chest':.91,'neck':1.03,'head':1.06,'crown':1.20,'waist':.45,'ribbon':.6,'bow':.6,'girdle':.7,'shoulder':.55}.get(name,1.16 if p in ['head','jaw'] or N[k]['group']=='face' else 1)
   if N[k]['group']=='hair':factor=.4 if name not in ('fringe','backHair') else .88
   if name in ('lumbar','chest','neck','head','clavicle'):factor*=1-.35*math.exp(-((f-22)/8)**2)
   if name=='crown':factor+=1.05*math.exp(-((f-22)/8)**2)
   if name in ('neck','head'):factor-=.62*math.exp(-((f-18)/8)**2)
   if name=='crown':factor+=.22*math.exp(-((f-19)/10)**2)
   if name in ('neck','head'):factor+=.12*math.exp(-((f-40)/10)**2)
   if name in ('neck','head'):factor+=.20*math.exp(-((f-38)/14)**2)+.25*math.exp(-((f-57)/6)**2)
   if name=='crown':factor-=.36*math.exp(-((f-40)/10)**2)+.26*math.exp(-((f-57)/6)**2)
   angle=t*factor
   if name in ('neck','head'):angle+=returnTilt[f]+.010*window(24,3)[f]
   d[k]=d[p]+rotate(v,angle)
  for side,sign in [('.R',1),('.L',-1)]:
   a=d['shoulder'+side];L1=N['elbow'+side]['lengthCm']*S;L2=N['wrist'+side]['lengthCm']*S
   q=np.clip(-span[f]/68,0,1)
   # Match the shoulder of the hanging sleeve while keeping both girdle links.
   root=d['clavicle'+side];g=d['girdle'+side]
   aim=a+np.array([-sign*4,8,6])*q+np.array([0,20.,18.])*t/.60
   lo=N['girdle'+side]['lengthCm']*S;hi=N['shoulder'+side]['lengthCm']*S
   r=unit(aim-root);l=np.clip(norm(aim-root),lo-hi+.2,lo+hi-1.8)
   a=root+l*r
   m0=(lo**2-hi**2+l**2)/(2*l)
   guideG=rotate(rest['girdle'+side]-rest['clavicle'+side],t*.6)
   d['girdle'+side]=root+m0*r+math.sqrt(max(0,lo**2-m0**2))*unit(guideG-r*(guideG@r))
   d['shoulder'+side]=a
   x=115.6+span[f]
   b=np.array([sign*x,930-(470.5+wy[f]+q*3),depth])
   u=unit(b-a);dist=min(norm(b-a),L1+L2-.2)
   b=a+dist*u;h=(dist*dist+L1*L1-L2*L2)/(2*dist)
   w=np.array([sign*(.10+.20*q),0,-1.])
   e=a+h*u+math.sqrt(max(0,L1*L1-h*h))*unit(w-u*(u@w))
   # Ease the IK solution into the locked rest configuration.
   strength=min(1,f/6,(80-f)/7)
   e=a+L1*unit((1-strength)*(rest['elbow'+side]-rest['shoulder'+side])+strength*(e-a))
   b=e+L2*unit((1-strength)*(rest['wrist'+side]-rest['elbow'+side])+strength*(b-e))
   d['elbow'+side]=e;d['wrist'+side]=b;d['pronation'+side]=(e+b)/2
   q=fingerCurl[f]
   for k in K:
    if k.endswith(side) and (N[k]['group']=='finger' or k.startswith('palm')):
     d[k]=b+rotate(rotate(rest[k]-rest['wrist'+side],-sign*.22*q,2),sign*.63*q,1)
  if f in locks:d=rest
  for k in K:P[k].append(d[k])
  angles.append([f,round(f/30,3),round(math.degrees(t),3),round(math.degrees(t*1.16),3),round(930-d['crown'][1],3),round(depth,2)])
 write(D/'angles.csv',angles)
 out={k:np.array(v) for k,v in P.items()}
 # Smooth the unit link directions before integrating the chain again.
 for side in ('.R','.L'):
  for name in ('girdle','shoulder','elbow','wrist'):
   k=name+side;parent=N[k]['parent']
   vec=np.array(P[k])-np.array(P[parent])
   diff=vec-vec[0]
   lam={'girdle':6,'shoulder':10,'elbow':66,'wrist':66}[name]
   sm=vec[0]+np.stack([smooth(list(enumerate(v)),lam) for v in diff.T],1)
   if name in ('elbow','wrist'):
    light=vec[0]+np.stack([smooth(list(enumerate(v)),3) for v in diff.T],1)
    sm=light+(sm-light)*late[:,None]
   out[k]=out[parent]+unit(sm)*N[k]['lengthCm']*S
  out['pronation'+side]=(out['wrist'+side]+out['elbow'+side])/2
  shift=out['wrist'+side]-np.array(P['wrist'+side])
  for k in K:
   if k.endswith(side) and (N[k]['group']=='finger' or k.startswith('palm')):out[k]+=shift
 for k in K:out[k][locks]=rest[k]
 return out
P=fit() if __name__=='__main__' else None
def blender(v):return Vector((v[0],v[2],v[1]))
def export():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.open_mainfile(filepath=str(V/'Nagi169-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Common_v6'];bpy.data.objects.remove(sc.objects['Explain_Display'],do_unlink=True)
 obj.animation_data_clear();obj.name='Nagi169_Bow_v6'
 sc.frame_start=0;sc.frame_end=80;sc.render.fps=30;sc.render.fps_base=1.
 sc.timeline_markers.clear()
 for f in [0,13,24,37,58,63,65,67,80]:sc.timeline_markers.new('Bow' if f not in locks else 'Idle',frame=f)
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
 sc.frame_set(25);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Bow-v6.blend'),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(D/'Bow-v6.blend'))
 sc=bpy.context.scene;obj=sc.objects['Nagi169_Bow_v6']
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
