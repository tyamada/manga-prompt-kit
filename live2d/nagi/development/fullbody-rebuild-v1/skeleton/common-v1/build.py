"""Blender 5.3, background, factory startup. Build the shared armature for two still poses."""
import bpy, math, csv, json, hashlib, statistics, copy
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
D=Path(__file__).resolve().parent
S=169/930
idle=json.loads((D/'../idle-v1/skeleton.json').read_text(encoding='utf8'))
nodes=idle['nodes']
views=idle['views']
for v in views:v.pop('points')
V='輪郭';E='推定'
ex=[]
base='../../artwork/N0275/v2/'
for row,a,s in zip(csv.DictReader((D/base/'audit/measurements.csv').open(encoding='utf-8-sig')),[90,45,0,-45,-90],['right90','right45','front','left45','left90']):
 src=base+'explain-'+s+'.png' if a else '../../../nagi-fullbody-new-art-v3/art/explain-02.png'
 w,h,cx,t,b=[int(row[k]) for k in ('幅','高さ','水平基準','頭頂','靴底')]
 v=dict(name=row['方向'].split('9')[0].split('4')[0],angle=a,src=src,w=w,h=h,cx=cx,top=t,floor=b,scale=(b-t)/930,obs={},sha256=row['SHA256'])
 for k,j,tol,kind in [('顎先','chin',3,V),('右肩中心','shoulder.R',10,E),('右肘','elbow.R',12,E),('右手首','wrist.R',5,E),('右親指先','thumbTip.R',5,V),('右中指先付近','middleTip.R',4,V),('左手首','wrist.L',5,E),('左指先','middleTip.L',4,V)]:
  if row[k+'X']:v['obs'][j]=[int(row[k+'X']),int(row[k+'Y']),kind,tol]
 ex.append(v)
ex=[ex[i] for i in [2,0,4,1,3]]
# Additional independent readings, front, right, left, right-oblique, left-oblique.
def obs(vv,k,tol,pts,kind=E):
 for v,p in zip(vv,pts,strict=True):
  if p:v['obs'][k]=[*p,kind,tol]
obs(ex,'shoulder.L',10,[(392,258),None,(516,386),(583,397),(610,390)])
obs(ex,'elbow.L',12,[(409,383),None,(519,581),(617,586),(622,580)])
obs(ex,'palm.R',7,[(186,361),(674,550),(289,545),(521,552),(220,548)])
obs(ex,'palm.L',7,[(431,540),None,(500,822),(668,826),(640,827)])
obs(views,'thumbTip.R',5,[(207,582),(498,880),None,(383,890),(365,877)],V)
obs(views,'thumbTip.L',5,[(433,582),None,(475,873),(654,888),(616,880)],V)
obs(ex,'thumbTip.L',5,[(423,571),None,(478,858),(651,871),(619,870)],V)
obs(ex,'pupil.R',3,[(301,143),(542,214),None,(513,220),(430,220)],V)
obs(ex,'pupil.L',3,[(345,143),None,(435,213),(569,223),(486,218)],V)
obs(ex,'nose',3,[(323,162),(579,239),(392,236),(559,253),(434,251)],V)
obs(ex,'neck',9,[(323,217),(484,323),(497,324),(505,334),(507,329)])
obs(ex,'chest',12,[(322,297),(496,449),(480,453),(514,455),(490,450)])
obs(ex,'lumbar',12,[(321,389),(493,590),(477,588),(519,596),(491,594)])
obs(ex,'pelvis',14,[(320,443),(491,673),(482,666),(515,679),(488,676)])
for name,tol,rows in [
 ('hip',15,[[(285,460),(355,460)],[(478,696),None],[None,(490,695)],[(476,704),(558,704)],[(444,700),(533,700)]]),
 ('knee',8,[[(291,670),(349,670)],[(473,1020),None],[None,(486,1016)],[(455,1025),(550,1025)],[(449,1023),(541,1023)]]),
 ('ankle',7,[[(280,915),(361,915)],[(462,1394),None],[None,(506,1388)],[(441,1398),(536,1398)],[(454,1398),(549,1398)]]),
 ('foot',8,[[(280,939),(361,939)],[(497,1429),None],[None,(465,1424)],[(466,1432),(563,1432)],[(416,1431),(521,1431)]]),
 ('toe',6,[[(284,967),(356,967)],[(576,1474),None],[None,(393,1467)],[(509,1478),(611,1478)],[(375,1476),(481,1476)]])]:
 for i,side in enumerate(['.R','.L']):obs(ex,name+side,tol,[r[i] for r in rows])
for v in views+ex:
 assert hashlib.sha256((D/v['src']).read_bytes()).hexdigest()==v['sha256']
# Fit a single set of lengths. Three chains: symmetric idle, explaining right and relaxed left.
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
def readings(vv,side):
 M=np.array([xyz(k+'.R') for k in chain])
 for j,key in enumerate(chain[1:],1):
  k=key+side
  m,r=raw(vv[0],k)
  z=[raw(v,k)[0][0]*np.sign(v['angle']) for v in vv[1:3] if k in v['obs']]
  M[j]=[m[0]*(-1 if side=='.R' else 1),m[1],np.mean(z)]
 return M
samples=[readings(views,'.R'),readings(views,'.L'),readings(ex,'.R'),readings(ex,'.L')]
def diffs(q):return np.array([p-(q[parent[i]] if i else basept) for i,p in enumerate(q)])
def solve(weight):
 d0=np.array([diffs(q) for q in samples])
 lens=dist(d0).mean(axis=0)
 lens[:2]=dist(diffs(np.array([xyz(k+".R") for k in chain])))[:2]
 dirs=np.array([(d0[0]+d0[1])/2,d0[2],d0[3]])
 dirs/=dist(dirs)[:,:,None]
 start=np.r_[lens[2:],dirs.flatten()]
 def decode(x):
  u=x[5:].reshape(3,7,3)
  lengths=np.r_[lens[:2],x[:5]]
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
   P[key]=q[4]+rot@(xyz(key)-old)*dist(dst)/dist(src)
 return P
poses=[pose(0),pose(1)]
for k,n in nodes.items():
 n['cm']=(poses[0][k]*S).tolist()
 if n['parent']:n['lengthCm']=float(dist(poses[0][k]-poses[0][n['parent']])*S)

def vec(k):
 x,y,z=nodes[k]['cm']
 return Vector((x,z,y))/100
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type="NONE"
arm=bpy.data.armatures.new('Nagi169_Common_v1')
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
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Nagi169.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'Nagi169.blend'))
scene=bpy.context.scene;obj=scene.objects['Nagi169_Common_v1']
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
sensitivity=[['shoulderElbowRadiusMultiplier','upperCm','forearmCm','palmCm','palmToMiddleCm']]
for w in (.5,1,2):
 q=Q if w==1 else solve(w)
 sensitivity.append([w,*np.round(dist(diffs(q[0]))[2:6]*S,5)])
csvout('sensitivity',sensitivity)
data=dict(id='Nagi169_Common_v1',poses=out)
(D/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('max delta cm',max(deltas),'scored',sum(r[-1]!='—' for r in rows))
