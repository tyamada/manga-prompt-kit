"""Blender 5.3, background, factory startup. Build the shared armature for two still poses."""
import bpy, math, csv, json, hashlib, statistics, copy
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
D=Path(__file__).resolve().parent
S=169/930
previous=json.loads((D/'../common-v2/skeleton.json').read_text(encoding='utf8'))['poses']
nodes=copy.deepcopy(previous[0]['nodes'])
views,ex=[copy.deepcopy(p['views']) for p in previous]

ends=['.R','.L']
def revise(vv,idx,tag,face,knees,feet):
 v=vv[idx]
 v['src']='art/'+tag+'.png'
 v['sha256']=hashlib.sha256((D/v['src']).read_bytes()).hexdigest()
 obs=v['obs']
 for key,p in zip(('pupil.R','pupil.L','nose','chin'),face):
  obs[key][:2]=p
 for side,knee,pts in zip(ends,knees,feet):
  obs['knee'+side][:2]=knee
  for key,xy in zip(('toe','foot','heelFloor','ballFloor'),pts):
   obs[key+side][:2]=xy
 # Hidden hip: infer projected separation from frontal readings, center from
 # knees, and height from the local pelvis plus the frontal vertical offset.
 front=vv[0]['obs']
 half=(front['hip.L'][0]-front['hip.R'][0])*v['scale']*math.cos(math.radians(v['angle']))/(2*vv[0]['scale'])
 center=statistics.mean(p[0] for p in knees)
 for side,sign in zip(ends,[-1,1]):
  y=obs['pelvis'][1]+(front['hip'+side][1]-front['pelvis'][1])*v['scale']/vv[0]['scale']
  obs['hip'+side][:2]=[round(center+sign*half,1),round(y,1)]
revise(views,3,'ia',[(522,229),(572,230),(571,258),(550,311)],[(467,1036),(539,1036)],
 [[(535,1476),(481,1431),(443,1496),(502,1496)],[(608,1474),(557,1428),(524,1496),(583,1496)]])
revise(views,4,'ib',[(436,227),(487,226),(432,253),(459,309)],[(468,1035),(539,1035)],
 [[(393,1474),(444,1429),(474,1496),(423,1496)],[(459,1475),(518,1431),(557,1496),(500,1496)]])
revise(ex,3,'ea',[(522,228),(571,229),(572,257),(550,311)],[(468,1037),(541,1037)],
 [[(535,1478),(481,1432)],[(608,1478),(558,1432)]])
revise(ex,4,'eb',[(436,226),(486,226),(433,253),(458,308)],[(468,1035),(540,1035)],
 [[(391,1476),(444,1431)],[(466,1476),(518,1431)]])
for k,xy in [('palm.R',[502,549]),('thumbTip.R',[500,503]),('middleTip.R',[535,586])]:
 ex[3]['obs'][k][:2]=xy
for f,vv in enumerate([views,ex]):
 for j,v in enumerate(vv):
  if v['src'].startswith('art/') and j<3:v['src']='../common-v2/'+v['src']
  b=previous[f]['views'][j]
  if b['src'].startswith('art/'):b['src']='../common-v2/'+b['src']
  for src in [v,b]:assert hashlib.sha256((D/src['src']).read_bytes()).hexdigest()==src['sha256']
  if j<3:assert v==b
  for k in b['obs']:
   if k.startswith(('shoulder','elbow','wrist')):assert v['obs'][k]==b['obs'][k]
   assert v['obs'][k][2:]==b['obs'][k][2:]
# Same two poses. Keep the v2 rotations intact.
poses=[{k:np.array(n['cm'])/S for k,n in p['nodes'].items()} for p in previous]
def bv(P,k):
 x,y,z=P[k]*S/100
 return Vector((x,z,y))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=str(D/'../common-v2/Nagi169-v2.blend'))
arm=bpy.context.scene.objects['Nagi169_Common_v2']
arm.name=arm.data.name='Nagi169_Common_v3'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Nagi169-v3.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'Nagi169-v3.blend'))
scene=bpy.context.scene;obj=scene.objects['Nagi169_Common_v3']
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
  assert math.dist(cm,previous[f]['nodes'][k]['cm'])<1e-5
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
  for group,names in [('肩肘手首',['shoulder','elbow','wrist']),('手',['palm','thumbTip','middleTip']),('足裏',['heelFloor','ballFloor']),('股関節',['hip']),('顔膝',['pupil','nose','chin','knee']),('全体',[])]:
   subset=[r for r in rows if r[0]==label and r[1]==v['name'] and r[-1]!='—' and (not names or r[2].split('.')[0] in names)]
   if not subset:continue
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
data=dict(id='Nagi169_Common_v3',poses=out)
(D/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(dict(**data,previous=previous),ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('max delta cm',max(deltas),'scored',sum(r[-1]!='—' for r in rows))

# Separate silhouette distance from manual in-shoe landmark estimates.
contact=[['pose','angle','point','version','x','floor','bottom','gapRawPx','visibility']]
for f,item in enumerate(out):
 for j in (3,4):
  for label,v in [('v2',previous[f]['views'][j]),('v3',item['views'][j])]:
   im=bpy.data.images.load(str((D/v['src']).resolve()),check_existing=False)
   w,h=im.size
   assert (w,h)==(v['w'],v['h'])
   pixels=np.empty(4*w*h,dtype=np.float32)
   im.pixels.foreach_get(pixels)
   alpha=pixels.reshape(h,w,4)[::-1,:,3]
   for k in ['heelFloor.R','ballFloor.R','heelFloor.L','ballFloor.L']:
    x=round(v['points'][k][0])
    bottom=int(np.flatnonzero(alpha[:,x]>.59)[-1])
    status='重なり注意' if k==('heelFloor.L' if j==3 else 'heelFloor.R') else '輪郭'
    contact.append([item['name'],v['angle'],k,label,x,v['floor'],bottom,v['floor']-bottom,status])
   bpy.data.images.remove(im)
csvout('sole',contact)
