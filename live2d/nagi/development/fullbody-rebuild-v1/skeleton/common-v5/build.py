"""Blender 5.3, background, factory startup. Build the shared armature for two still poses."""
import bpy, math, csv, json, hashlib, statistics, copy
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
D=Path(__file__).resolve().parent
S=169/930
previous=json.loads((D/'../common-v4/skeleton.json').read_text(encoding='utf8'))['poses']
nodes=copy.deepcopy(previous[0]['nodes'])
views,ex=[copy.deepcopy(p['views']) for p in previous]

ends=['.R','.L']
def update(v,file,points):
 v['src']='art/'+file+'.png'
 v['sha256']=hashlib.sha256((D/v['src']).read_bytes()).hexdigest()
 for k,p in points.items():v['obs'][k][:2]=p
# Re-read the frontal knee axes at the height indicated by the two unchanged oblique readings.
front=ex[0]
img=bpy.data.images.load(str((D/front['src']).resolve()),check_existing=False)
w,h=img.size
px=np.empty(4*w*h,dtype=np.float32)
img.pixels.foreach_get(px)
alpha=px.reshape(h,w,4)[::-1,:,3]
measurements=[['point','fromRight45','fromLeft45','row','outerOrLeft','innerOrRight','axisX']]
for side in ends:
 key='knee'+side
 yy=[front['floor']-(v['floor']-v['obs'][key][1])*front['scale']/v['scale'] for v in ex[3:5]]
 y=round(statistics.mean(yy))
 limits=(240,320) if side=='.R' else (320,400)
 spans=[]
 for row in range(y-2,y+3):
  xs=np.flatnonzero(alpha[row,slice(*limits)]>.59)+limits[0]
  axis=float((xs[0]+xs[-1])/2)
  spans.append(axis)
  measurements.append([key,*np.round(yy,3),row,xs[0],xs[-1],axis])
 front['obs'][key][:2]=[statistics.median(spans),y]
bpy.data.images.remove(img)
update(ex[1],'er',{'knee.R':[475,1032],'neck':[478,332],'pupil.R':[536,223],'nose':[576,252],'chin':[546,305]})
update(ex[2],'el',{'knee.L':[488,1028],'toe.L':[384,1467]})
update(views[1],'ir',{'chin':[546,306],'nose':[576,252],'pupil.R':[536,224]})
update(views[2],'il',{'chin':[422,305],'nose':[390,251],'pupil.L':[431,224],'thumbTip.L':[472,880]})
update(ex[3],'ea',{'thumbTip.L':[624,872],'middleTip.L':[613,903]})
for f,vv in enumerate([views,ex]):
 for j,v in enumerate(vv):
  b=previous[f]['views'][j]
  for src in [b,v]:
   if src['src'].startswith('art/') and (src is b or j==4 or (not f and j==3)):
    src['src']='../common-v4/'+src['src']
   assert hashlib.sha256((D/src['src']).read_bytes()).hexdigest()==src['sha256']
  if j==0:assert v['sha256']==b['sha256']
  for k in b['obs']:
   if v['obs'][k]!=b['obs'][k]:
    assert k in ('knee.R','knee.L','neck','pupil.R','pupil.L','nose','chin','toe.L','thumbTip.L','middleTip.L')
   assert v['obs'][k][2:]==b['obs'][k][2:]
# Same two poses. Keep the v4 rotations intact.
poses=[{k:np.array(n['cm'])/S for k,n in p['nodes'].items()} for p in previous]
def bv(P,k):
 x,y,z=P[k]*S/100
 return Vector((x,z,y))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=str(D/'../common-v4/Nagi169-v4.blend'))
arm=bpy.context.scene.objects['Nagi169_Common_v4']
arm.name=arm.data.name='Nagi169_Common_v5'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Nagi169-v5.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'Nagi169-v5.blend'))
scene=bpy.context.scene;obj=scene.objects['Nagi169_Common_v5']
def csvout(name,rows):
 with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as file:
  csv.writer(file,lineterminator='\n').writerows(rows)
csvout('knee-axis',measurements)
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
  for group,names in [('肩肘手首',['shoulder','elbow','wrist']),('手',['palm','thumbTip','middleTip']),('指先',['thumbTip','middleTip']),('足裏',['heelFloor','ballFloor']),('股関節',['hip']),('顔膝',['pupil','nose','chin','knee']),('全体',[])]:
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
data=dict(id='Nagi169_Common_v5',poses=out)
(D/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(dict(**data,previous=previous),ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('max delta cm',max(deltas),'scored',sum(r[-1]!='—' for r in rows))

# Separate silhouette distance from manual in-shoe landmark estimates.
contact=[['pose','angle','point','version','x','floor','bottom','gapRawPx','visibility']]
for f,item in enumerate(out):
 for j in (3,4):
  for label,v in [('v4',previous[f]['views'][j]),('v5',item['views'][j])]:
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

# Check the hidden heel independently of the foreground silhouette.
layers=[['pose','view','side','sourceX','heelX','floor','bottom','gapRawPx','sha256']]
for f,item in enumerate(out):
 for j,suff,side,shift in [(3,'a','.L',74),(4,'b','.R',-74)]:
  v=item['views'][j]
  file=D/'../common-v4/heel'/('ie'[f]+suff+'.png')
  im=bpy.data.images.load(str(file),check_existing=False)
  w,h=im.size
  px=np.empty(4*w*h,dtype=np.float32)
  im.pixels.foreach_get(px)
  alpha=px.reshape(h,w,4)[::-1,:,3]
  x=round(v['points']['heelFloor'+side][0])
  bottom=int(np.flatnonzero(alpha[:,x]>.59)[-1])
  layers.append([item['name'],v['name'],side,x-shift,x,v['floor'],bottom,v['floor']-bottom,hashlib.sha256(file.read_bytes()).hexdigest()])
  bpy.data.images.remove(im)
csvout('heel-layers',layers)
