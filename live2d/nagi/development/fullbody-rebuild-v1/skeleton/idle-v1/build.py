"""N0278 only. Run with Blender 5.3 in background, factory startup."""
import bpy, math, json, csv, hashlib, statistics
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
S=169/930
art='../../artwork/N0278/'
views=[]
for name,angle,src,w,h,cx,top,floor in [
 ('正面',0,'../../../nagi-fullbody-new-art-v3/art/idle.png',640,1024,320,51,981),
 ('右側',90,art+'v5/idle-right90.png',1008,1561,493,74,1494),
 ('左側',-90,art+'v5/idle-left90.png',1008,1561,472,74,1487),
 ('右前',45,art+'v3/idle-right45.png',1007,1562,513,80,1496),
 ('左前',-45,art+'v4/idle-left45.png',1008,1560,488,77,1496)]:
 views.append(dict(name=name,angle=angle,src=src,w=w,h=h,cx=cx,top=top,floor=floor,
                   scale=(floor-top)/930,sha256=hashlib.sha256((D/src).read_bytes()).hexdigest(),obs={}))
# Native pixels. A tuple is a single midline point. Paired data are in anatomical R,L order.
# Widths are provisional reading windows in 930px space, not an anatomical confidence interval.
def mark(key,kind,tol,*rows):
 for v,row in zip(views,rows,strict=True):
  if row is None: continue
  for suffix,pt in (zip(('.R','.L'),row) if isinstance(row,list) else [('',row)]):
   if pt:v['obs'][key+suffix]=[*pt,kind,tol]
V='輪郭'; E='推定'
mark('chin',V,3,(323,203),(549,306),(426,305),(541,311),(461,309))
mark('nose',V,3,(323,168),(578,248),(391,249),(559,262),(434,260))
mark('pupil',V,3,[(301,149),(345,149)],[(540,224),None],[None,(435,224)],[(513,229),(569,232)],[(431,229),(486,226)])
mark('neck',E,9,(322,222),(483,335),(496,334),(502,342),(510,342))
mark('chest',E,12,(321,305),(495,463),(479,465),(514,466),(492,466))
mark('lumbar',E,12,(320,390),(492,592),(477,589),(517,595),(490,594))
mark('pelvis',E,14,(320,445),(490,674),(480,672),(516,681),(488,680))
def pair(k,t,f,r,l,a,b,kind=E):
 mark(k,kind,t,f,[r,None],[None,l],a,b)
pair('shoulder',10,[(246,266),(394,266)],(462,403),(516,400),[(403,408),(587,407)],[(403,407),(610,405)])
pair('elbow',12,[(229,389),(411,389)],(459,596),(516,589),[(397,598),(619,595)],[(386,594),(618,593)])
pair('wrist',5,[(204,523),(436,523)],(473,795),(499,790),[(367,799),(654,799)],[(351,795),(638,797)])
pair('palm',6,[(198,550),(442,550)],(475,837),(497,834),[(367,844),(661,841)],[(346,838),(638,838)])
pair('middleTip',4,[(199,599),(441,599)],(477,914),(494,909),[(380,915),(649,913)],[(358,913),(626,913)],V)
pair('hip',15,[(284,462),(356,462)],(477,701),(491,700),[(475,706),(560,706)],[(444,704),(531,704)])
pair('knee',8,[(285,679),(353,679)],(473,1033),(487,1028),[(454,1036),(548,1036)],[(449,1035),(540,1035)])
pair('ankle',7,[(286,915),(354,915)],(461,1393),(506,1387),[(440,1396),(536,1396)],[(454,1395),(548,1395)])
pair('foot',8,[(286,938),(354,938)],(497,1427),(466,1422),[(466,1431),(563,1428)],[(416,1429),(521,1431)])
pair('toe',6,[(287,966),(353,966)],(575,1473),(375,1466),[(509,1476),(611,1474)],[(374,1474),(481,1475)])
pair('heelFloor',5,[None,None],(452,1492),(511,1485),[(427,1496),(533,1494)],[(458,1495),(561,1496)])
pair('ballFloor',5,[(287,981),(353,981)],(534,1494),(433,1487),[(496,1496),(593,1494)],[(414,1495),(519,1496)])
def norm(i,k):
 v=views[i]; x,y=v['obs'][k][:2]
 return ((x-v['cx'])/v['scale'],51+(y-v['top'])/v['scale'])
def fit(k,paired=False):
 # Width from frontal, depth from both profiles. Diagonals withheld.
 r,l=(k+'.R',k+'.L') if paired else (k,k)
 x=(norm(0,l)[0]-norm(0,r)[0])/2
 y=(norm(0,l)[1]+norm(0,r)[1])/2
 z=(norm(1,r)[0]-norm(2,l)[0])/2
 return (x,y,z)
nodes={}
def add(k,parent,p,group='body'):
 x,y,z=p
 nodes[k]=dict(parent=parent,group=group,cm=[round(n*S,7) for n in (x,981-y,z)])
add('floor',None,(0,981,0),'root')
for k,parent in [('pelvis','floor'),('lumbar','pelvis'),('chest','lumbar'),('neck','chest')]:
 add(k,parent,fit(k))
add('head','neck',(0,157,-5))
add('jaw','head',(0,164,2))
add('chin','jaw',fit('chin'),'face')
add('crown','head',(0,51,-4),'guide')
add('nose','head',fit('nose'),'face')
add('mouth','head',(0,183,45),'face')
add('collar','neck',(0,236,21),'cloth')
add('ribbon','collar',(0,253,41),'cloth')
add('waist','lumbar',(0,390,3),'cloth')
add('backHair','head',(0,113,-74),'hair')
add('fringe','head',(0,87,42),'hair')
for side,s in [('.R',1),('.L',-1)]:
 def put(k,parent,p,group='body'):
  x,y,z=p
  add(k+side,parent if parent in ('pelvis','chest','head','ribbon','waist') else parent+side,(s*x,y,z),group)
 put('clavicle','chest',(15,247,9))
 put('girdle','clavicle',(60,255,-19))
 for k,parent in [('shoulder','girdle'),('elbow','shoulder'),('wrist','elbow'),('palm','wrist'),('hip','pelvis'),('knee','hip'),('ankle','knee'),('foot','ankle'),('toe','foot')]:
  put(k,parent,fit(k,True))
 e,w=fit('elbow',True),fit('wrist',True)
 put('pronation','elbow',[(a+b)/2 for a,b in zip(e,w)],'axis')
 put('heelFloor','ankle',(34,981,-26),'contact')
 put('ballFloor','foot',(33,981,26),'contact')
 # Finger fan from palm to the drawn fingertip envelope. Flexion is a rest hypothesis.
 put('thumbCMC','palm',(114,544,-4),'finger')
 put('thumbMCP','thumbCMC',(110,555,2),'finger')
 put('thumbIP','thumbMCP',(109,569,4),'finger')
 put('thumbTip','thumbIP',(110,581,1),'finger')
 for finger,x,y,z,tx,ty,tz in [('index',117,560,4,116,593,-2),('middle',123,561,-5,*fit('middleTip',True)),('ring',129,560,-13,125,595,-17),('little',134,558,-21,130,585,-22)]:
  parent='palm'
  for label,t in [('MCP',0),('PIP',.46),('DIP',.77),('Tip',1)]:
   put(finger+label,parent,(x+(tx-x)*t+2*math.sin(math.pi*t),y+(ty-y)*t,z+(tz-z)*t), 'finger')
   parent=finger+label
 x,y,z=fit('pupil',True)
 put('eye','head',(x,y,z-8),'face')
 put('pupil','eye',(x,y,z),'face')
 put('gaze','eye',(x,y,z+24),'axis')
 for k,p in [('brow',(x,133,z)),('upperLid',(x,144,z+1)),('lowerLid',(x,154,z)),('lipCorner',(7,183,44)),('ear',(51,153,-9))]:
  put(k,'head',p,'face')
 for k,p in [('shortHair',(46,120,34)),('longHair',(48,123,-15)),('sideBack',(47,117,-47))]:
  put(k,'head',p,'hair')
 put('bow','ribbon',(24,252,42),'cloth')
 put('skirt','waist',(49,398,0),'cloth')

# The center of the two pupils, nose and chin in the frontal drawing is 3px right of the body.
head_dx=(norm(0,'pupil.R')[0]+norm(0,'pupil.L')[0])/2
for key,node in nodes.items():
 if key in ('head','jaw') or node['group'] in ('face','hair','guide') or key.startswith('gaze'):
  node['cm'][0]=round(node['cm'][0]-head_dx*S,7)
def vec(k):
 x,y,z=nodes[k]['cm']
 return Vector((x,z,y))/100
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type="NONE"
arm=bpy.data.armatures.new('N0278_Idle169_v1')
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
bpy.ops.wm.save_as_mainfile(filepath=str(D/'N0278.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'N0278.blend'))
arm=bpy.context.scene.objects['N0278_Idle169_v1'].data
def csvout(name,rows):
 with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f,lineterminator='\n').writerows(rows)
lengths=[['end','parent','group','cm','mirrorDeltaCm','reopenDeltaCm','maxReconstructionDeltaCm']]
rows=[['view','node','status','rawX','rawY','estX','estY','dx930','dy930','error930','radius930','check']]
checks=[]
for v in views:
 a=math.radians(v['angle']);c=math.cos(a);s=math.sin(a)
 v['points']={}
 for k,n in nodes.items():
  pos=arm.bones[k].tail_local if k!='floor' else arm.bones['pelvis'].head_local
  x,z,y=[i*100/S for i in pos]
  u=-x*c+z*s;depth=x*s+z*c
  px=v['cx']+u*v['scale'];py=v['floor']-y*v['scale']
  v['points'][k]=[px,py,depth]
  obs=v['obs'].get(k)
  if obs:
   ox,oy,mode,tol=obs
   dx=(px-ox)/v['scale'];dy=(py-oy)/v['scale']
   err=math.hypot(dx,dy);ok=err<=tol+1e-5
   rows.append([v['name'],k,mode,ox,oy,round(px,2),round(py,2),round(dx,2),round(dy,2),round(err,2),tol,'内' if ok else '外'])
  else:
   hidden=(abs(v['angle'])==90 and k.endswith('.L' if s>0 else '.R'))
   rows.append([v['name'],k,'遮蔽' if hidden else '未採点',None,None,round(px,2),round(py,2),None,None,None,None,'—'])
 for mode in [V,E]:
  subset=[r for r in rows if r[0]==v['name'] and r[2]==mode]
  errs=[r[9] for r in subset]
  checks.append([v['name'],mode,len(errs),round(statistics.median(errs),2),max(errs),','.join(r[1] for r in subset if r[-1]=='外')])
 for k in ('heelFloor.R','ballFloor.R','heelFloor.L','ballFloor.L'):
  assert abs(v['points'][k][1]-v['floor'])<1e-5
for k,n in nodes.items():
 p=n['parent']
 if not p:continue
 length=math.dist(n['cm'],nodes[p]['cm'])
 b=arm.bones[k]
 assert length>0 and (b.parent.name if b.parent else 'floor')==p
 n['lengthCm']=length
 n['axesBlenderXYZ']=[list(b.matrix_local.to_3x3().col[i]) for i in range(3)]
 n['limitsDeg']=None
 mirror=k[:-2]+('.R' if k.endswith('.L') else '.L')
 delta=None
 if mirror in nodes:
  m=nodes[mirror]
  delta=abs(length-math.dist(m['cm'],nodes[m['parent']]['cm']))
  assert delta<1e-6
 errors=[]
 for v in views:
  x,y,z=v['points'][k];u,w,d=v['points'][p]
  errors.append(abs(length-S*math.hypot((x-u)/v['scale'],(y-w)/v['scale'],z-d)))
 assert max(errors)<.0001 and abs(length-b.length*100)<.0001
 lengths.append([k,p,n['group'],round(length,6),delta,round(abs(length-b.length*100),8),round(max(errors),8)])
csvout('lengths',lengths);csvout('projection',rows);csvout('summary',[['view','mode','n','median','max','outside']]+checks)
data=dict(id='N0278_Idle169_v1',coordinates='cm, right/up/forward',nodes=nodes,views=views)
(D/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('RESULT',len(nodes),len(rows)-1,max(r[-1] for r in lengths[1:]))

segments=[['view','start','end','restCm','projected930','read930','projectedMinusRead930','depthCm','recoveredCm']]
for v in views:
 for k,n in nodes.items():
  p=n['parent']
  if not p:continue
  if k.startswith('middleTip'):p='wrist'+k[-2:]
  a,b=v['points'][p],v['points'][k]
  proj=math.dist(a[:2],b[:2])/v['scale']
  r=math.dist(nodes[p]['cm'],n['cm'])
  depth=(b[2]-a[2])*S
  o=v['obs']
  read=math.dist(o[k][:2],o[p][:2])/v['scale'] if k in o and p in o else None
  segments.append([v['name'],p,k,round(r,5),round(proj,3),round(read,3) if read!=None else '',round(proj-read,3) if read!=None else '',round(depth,4),round(math.hypot(proj*S,depth),5)])
csvout('segments',segments)
for k in ['elbow.R','wrist.R','middleTip.R','knee.R','ankle.R','foot.R','toe.R']:
 matches=[r for r in segments[1:] if r[2][:-2]==k[:-2] and r[5]!='']
 print(k,matches[0][3],'max absolute 2D difference',max(abs(r[6]) for r in matches))
