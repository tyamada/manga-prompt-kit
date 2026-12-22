"""Blender 5.3, background, factory startup. Build the shared armature for two still poses."""
import bpy, math, csv, json, hashlib, statistics, copy
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
D=Path(__file__).resolve().parent
S=169/930
previous=json.loads((D/'../common-v1/skeleton.json').read_text(encoding='utf8'))['poses']
nodes=copy.deepcopy(previous[0]['nodes'])
views,ex=[copy.deepcopy(p['views']) for p in previous]
# Registration readings, full resolution. Preserve the original labels and radii.
def revise(v,file,r,l=None,legs=None):
 v['src']='art/'+file+'.png'
 v['sha256']=hashlib.sha256((D/v['src']).read_bytes()).hexdigest()
 for side,pts in zip(['.R','.L'],[r,l]):
  if pts:
   for k,xy in zip(('shoulder','elbow','wrist','palm','thumbTip','middleTip'),pts):
    v['obs'][k+side][:2]=xy
 if legs:
  for side,pts in zip(['.R','.L'],legs):
   for k,xy in zip(('knee','ankle','foot','toe','heelFloor','ballFloor'),pts):
    v['obs'][k+side][:2]=xy
revise(ex[1],'er',[(473,390),(426,551),(632,544),(674,550),(703,494),(742,580)])
revise(ex[3],'ea',[(422,394),(378,556),(483,551),(507,554),(497,501),(535,586)],
 [(553,397),(573,586),(603,787),(619,826),(610,871),(614,897)],
 [[(468,1025),(454,1398),(479,1432),(529,1478)],[(541,1025),(527,1398),(554,1432),(602,1478)]])
revise(ex[4],'eb',[(419,391),(415,552),(255,548),(214,548),(180,501),(153,583)],
 [(601,390),(613,580),(625,784),(625,827),(604,870),(617,898)],
 [[(468,1023),(473,1398),(435,1431),(391,1476)],[(540,1023),(548,1398),(520,1431),(474,1476)]])
revise(views[3],'ia',[(397,408),(390,598),(371,799),(371,844),(381,890),(374,915)],
 [(567,407),(588,595),(623,799),(631,841),(625,888),(626,913)],
 [[(467,1036),(453,1396),(479,1431),(529,1476),(440,1496),(519,1496)],[(539,1036),(527,1396),(554,1428),(602,1474),(524,1494),(588,1494)]])
revise(views[4],'ib',[(420,407),(413,594),(378,795),(373,838),(375,883),(366,913)],
 [(597,405),(613,593),(633,797),(633,838),(611,880),(621,913)],
 [[(468,1035),(473,1395),(435,1429),(393,1474),(477,1495),(433,1495)],[(539,1035),(547,1395),(520,1431),(467,1475),(560,1496),(517,1496)]])
for v in views+ex:
 assert hashlib.sha256((D/v['src']).read_bytes()).hexdigest()==v['sha256']
for k,n in nodes.items():
 p=n['parent']
 if p:
  vec=np.subtract(previous[0]['nodes'][k]['cm'],previous[0]['nodes'][p]['cm'])
  n['cm']=(nodes[p]['cm']+vec*n['lengthCm']/np.linalg.norm(vec)).tolist()
def xyz(k):
 return np.array(nodes[k]['cm'])/S
def unit(x):return x/np.linalg.norm(x)
def dist(x):return np.linalg.norm(x,axis=-1)
chain=['girdle','shoulder','elbow','wrist','palm','middleTip','thumbTip']
parent=[-1,0,1,2,3,4,4]
ends=['.R','.L']
basept=xyz('clavicle.R')
def raw(v,key):
 x,y,_,r=v['obs'][key]
 return np.array([(x-v['cx'])/v['scale'],(v['floor']-y)/v['scale']]),r
def diffs(q):return np.array([p-(q[parent[i]] if i else basept) for i,p in enumerate(q)])
def solve(weight):
 Q0=np.array([[np.array(previous[f]['nodes'][k+s]['cm'])/S*[(-1 if s=='.L' else 1),1,1] for k in chain] for f,s in [(0,'.R'),(1,'.R'),(1,'.L')]])
 Q0[0]=[xyz(k+'.R') for k in chain]
 lens=dist(diffs(Q0[0]))
 dirs=np.array([diffs(q) for q in Q0])
 dirs/=dist(dirs)[:,:,None]
 start=dirs.flatten()
 def decode(x):
  u=x.reshape(3,7,3)
  lengths=lens
  offset=u/dist(u)[:,:,None]*lengths[None,:,None]
  Q=np.empty_like(offset)
  for i,p in enumerate(parent):Q[:,i]=offset[:,i]+(Q[:,p] if i else basept)
  return Q,u
 rows=[]
 for f,vv in enumerate([views,ex]):
  for vi,v in enumerate(vv[:3]):
   for si,side in enumerate(ends):
    for j,key in enumerate(chain):
     k=key+side
     if k not in v['obs']:continue
     p,r=raw(v,k)
     for axis,l,coord in [(vi and 2 or 0,(-1 if si==0 else 1) if not vi else np.sign(v['angle']),0),(1,1,1)]:
      rows.append([0 if not f else 1+si,j,axis,l,p[coord],r*(weight if j in (1,2) else 1)*(1.414 if axis==1 and vi else 1)])
 I,J,K,L,T,R=np.array(rows).T
 I,J,K=I.astype(int),J.astype(int),K.astype(int)
 def residual(x):
  q,u=decode(x)
  return np.r_[(q[I,J,K]*L-T)/R,((dist(u)-1)*5).ravel(),((u-dirs)*1.2).ravel(),((q[:,0]-xyz('girdle.R'))/8).ravel()]
 x=start.copy();lam=.01
 for it in range(70):
  f=residual(x)
  Jm=np.stack([(residual(x+h)-f)/1e-5 for h in np.eye(len(x))*1e-5],axis=1)
  d=np.linalg.solve(Jm.T@Jm+lam*np.eye(len(x)),-Jm.T@f)
  if np.linalg.norm(d)<1e-6:break
  if np.linalg.norm(residual(x+d))<np.linalg.norm(f):x+=d;lam=max(lam/3,1e-8)
  else:lam*=6
 return decode(x)[0]
Q=solve(1)
Q[0]=[xyz(k+".R") for k in chain]
for q in Q:print('centers',np.round(q,1),'length',np.round(dist(diffs(q))*S,3))

def frame(d,aux):
 e1=unit(d);e2=unit(aux-e1*np.dot(aux,e1))
 return np.stack([e1,e2,np.cross(e1,e2)],axis=1)
def pose(f):
 P={k:xyz(k) for k in nodes}
 for si,side in enumerate(ends):
  q=Q[(1+si) if f else 0]*[1 if not si else -1,1,1]
  for name,pt in zip(chain,q):P[name+side]=pt
  P['pronation'+side]=(q[2]+q[3])/2
  old=xyz('palm'+side)
  a=frame(xyz('middleTip'+side)-old,xyz('thumbTip'+side)-old)
  b=frame(q[5]-q[4],q[6]-q[4])
  for key,n in nodes.items():
   if not key.endswith(side) or n['group']!='finger':continue
   thumb=key.startswith('thumb')
   src=xyz(('thumbTip' if thumb else 'middleTip')+side)-old
   dst=q[6 if thumb else 5]-q[4]
   if thumb:
    rot=frame(dst,b[:,0])@frame(src,a[:,0]).T
   else:rot=b@a.T
   P[key]=q[4]+rot@(xyz(key)-old)
 return P
poses=[pose(0),pose(1)]
for k,n in nodes.items():
 n['cm']=(poses[0][k]*S).tolist()
 if n['parent']:assert abs(n['lengthCm']-dist(poses[0][k]-poses[0][n['parent']])*S)<.00005,k

def vec(k):
 x,y,z=nodes[k]['cm']
 return Vector((x,z,y))/100
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type="NONE"
arm=bpy.data.armatures.new('Nagi169_Common_v2')
obj=bpy.data.objects.new(arm.name,arm)
scene=bpy.context.scene
scene.collection.objects.link(obj)
scene.unit_settings.system='METRIC'
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
obj.show_in_front=True
arm.display_type='STICK'
cols={g:arm.collections.new(g) for g in sorted(set(v['group'] for v in nodes.values()))}
bpy.ops.object.mode_set(mode='EDIT')
for k,n in nodes.items():
 p=n['parent']
 if not p:continue
 b=arm.edit_bones.new(k)
 b.head=vec(p);b.tail=vec(k)
 if p!='floor':
  b.parent=arm.edit_bones[p]
  b.use_connect=True
 b.use_deform=n['group'] in ('body','finger') and k!='pelvis'
 b.align_roll(Vector((0,1,0)) if abs((b.tail-b.head).normalized().y)<.93 else Vector((0,0,1)))
 cols[n['group']].assign(b)
bpy.ops.object.mode_set(mode='OBJECT')
for c in arm.collections:
 c.is_visible=c.name in ['body','finger','face','contact']
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  rv=area.spaces.active.region_3d
  rv.view_distance=2.7;rv.view_location=(0,0,.845);rv.view_perspective='ORTHO'
  rv.view_rotation=Vector((0,-1,0)).to_track_quat('-Z','Y')

scene.frame_start=1;scene.frame_end=2;scene.render.fps=30
def bv(P,k):
 x,y,z=P[k]*S/100
 return Vector((x,z,y))
# Two stills, rotation only. No scale keys or independent translations.
for f,P in enumerate(poses):
 scene.frame_set(f+1)
 scene.timeline_markers.new(('Idle N0278','Explain N0275 F25')[f],frame=f+1)
 for pb in obj.pose.bones:
  p=nodes[pb.name]['parent']
  if not p:continue
  rest=pb.bone.matrix_local.to_3x3()
  rel=pb.parent.bone.matrix_local.to_3x3().inverted()@rest if pb.parent else rest
  basis=pb.parent.matrix.to_3x3()@rel if pb.parent else rel
  aim=bv(P,pb.name)-bv(P,p)
  pb.rotation_mode='QUATERNION'
  pb.rotation_quaternion=Vector((0,1,0)).rotation_difference((basis.inverted()@aim).normalized())
  pb.keyframe_insert('rotation_quaternion',frame=f+1)
  bpy.context.view_layer.update()
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Nagi169-v2.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'Nagi169-v2.blend'))
scene=bpy.context.scene;obj=scene.objects['Nagi169_Common_v2']
def csvout(name,rows):
 with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as file:
  csv.writer(file,lineterminator='\n').writerows(rows)
out=[];rows=[];segments=[];checks=[];lengths=[];coords=[];deltas=[]
for f,(P,vv) in enumerate(zip(poses,[views,ex])):
 label=['待機','説明'][f]
 scene.frame_set(f+1);bpy.context.view_layer.update()
 info=copy.deepcopy(nodes)
 out.append(dict(name=label,nodes=info,views=vv))
 for k,n in info.items():
  p=n['parent']
  pos=obj.pose.bones[k].tail if p else obj.pose.bones['pelvis'].head
  assert (pos-bv(P,k)).length<.00001,(f,k,pos,bv(P,k))
  cm=[pos.x*100,pos.z*100,pos.y*100]
  n['cm']=cm
  coords.append([label,k,p,*[round(x,5) for x in cm]])
  if p:
   n['axesBlenderXYZ']=[list(obj.pose.bones[k].matrix.to_3x3().col[i]) for i in range(3)]
   l=math.dist(cm,info[p]['cm']);e=abs(l-n['lengthCm'])
   deltas.append(e)
   assert e<.0001,(k,e)
   if k.endswith('.R'):assert abs(n['lengthCm']-nodes[k[:-1]+'L']['lengthCm'])<.00001,k
   lengths.append([label,k,p,n['group'],round(n['lengthCm'],7),round(l,7),round(e,8)])
 for v in vv:
  a=math.radians(v['angle']);c=math.cos(a);s=math.sin(a)
  v['points']={};o=v['obs']
  for k,n in info.items():
   x,y,z=[i/S for i in n['cm']]
   px=v['cx']+(-x*c+z*s)*v['scale'];py=v['floor']-y*v['scale']
   v['points'][k]=[px,py,x*s+z*c]
   if n['group']=='contact':assert abs(py-v['floor'])<.0005
   status='未採点'
   if abs(v['angle'])==90 and k.endswith('.L' if s>0 else '.R'):status='遮蔽'
   if f and v['angle']==-90 and k.startswith(('wrist.R','palm.R','middle','index','ring','little','thumb')):status='未採点'
   vals=[None,None,None,None,None,None,'—']
   if k in o:
    ox,oy,status,tol=o[k];dx=(px-ox)/v['scale'];dy=(py-oy)/v['scale']
    err=math.hypot(dx,dy);vals=[ox,oy,round(dx,3),round(dy,3),round(err,3),tol,'内' if err<=tol+.0001 else '外']
   rows.append([label,v['name'],k,status,round(px,3),round(py,3),*vals])
  for side in ends:
   for start,end in [('shoulder','elbow'),('elbow','wrist'),('wrist','palm'),('palm','middleTip'),('wrist','middleTip'),('wrist','thumbTip')]:
    k=start+side;j=end+side;A,B=v['points'][k],v['points'][j]
    l=math.dist(A[:2],B[:2])/v['scale']
    z=B[2]-A[2];measure=math.dist(o[k][:2],o[j][:2])/v['scale'] if k in o and j in o else None
    actual=math.dist(info[k]['cm'],info[j]['cm'])
    assert abs(actual-math.hypot(l,z)*S)<.00001
    segments.append([label,v['name'],k,j,round(actual,5),round(l,3),round(z*S,3),round(measure,3) if measure else '',round(l-measure,3) if measure else ''])
  for group,names in [('肩肘手首',['shoulder','elbow','wrist']),('手',['palm','thumbTip','middleTip']),('全体',[])]:
   subset=[r for r in rows if r[0]==label and r[1]==v['name'] and r[-1]!='—' and (not names or r[2].split('.')[0] in names)]
   worst=max(subset,key=lambda r:r[10])
   checks.append([label,v['name'],group,len(subset),round(statistics.median(r[10] for r in subset),2),round(worst[10],2),worst[2],sum(r[-1]=='外' for r in subset)])
csvout('projection',[['pose','view','point','mode','projectX','projectY','readX','readY','dx930','dy930','err930','radius','check']]+rows)
csvout('summary',[['pose','view','group','count','median','max','point','outside']]+checks)
csvout('segments',[['pose','view','from','to','cm','projection930','depthCm','read930','difference930']]+segments)
csvout('lengths',[['pose','end','parent','group','restCm','reopenedCm','diffCm']]+lengths)
csvout('positions',[['pose','joint','parent','rightCm','upCm','forwardCm']]+coords)
compare=[['pose','view','point','before930','after930','change930','oldReadX','oldReadY','newReadX','newReadY']]
for f,item in enumerate(out):
 for k,n in item['nodes'].items():
  if n['parent']:assert n['lengthCm']==previous[f]['nodes'][k]['lengthCm']
 for v,b in zip(item['views'],previous[f]['views']):
  for k,o in v['obs'].items():
   x,y=[math.dist(m['obs'][k][:2],m['points'][k][:2])/m['scale'] for m in (b,v)]
   compare.append([item['name'],v['name'],k,round(x,3),round(y,3),round(y-x,3),*b['obs'][k][:2],*o[:2]])
csvout('comparison',compare)
data=dict(id='Nagi169_Common_v2',poses=out)
(D/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(dict(**data,previous=previous),ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('max delta cm',max(deltas),'scored',sum(r[-1]!='—' for r in rows))
