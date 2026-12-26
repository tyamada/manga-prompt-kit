import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(1,str(Path(__file__).resolve().parent.parent/'bow-v2'))
from solve import *
from landmarks import locate
D=Path(__file__).resolve().parent
data=json.loads((D/'../bow-v2/motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
Q=data['localWXYZ']
bpy.ops.wm.open_mainfile(filepath=str(D/'../bow-v2/Bow-v2.blend'))
scene=bpy.context.scene;rig=scene.objects['Nagi169_Bow_v2']
for f in range(T):
 scene.frame_set(f);bpy.context.view_layer.update()
 for k in K[1:]:
  v=rig.pose.bones[k].tail
  assert norm(np.array([v.x,v.z,v.y])*100*S-P[k][f])<.001

def step(a):return np.diff(a,axis=0,prepend=a[:1])
def stats(u):return [round(float(np.median(u)),6),round(float(max(u)),6),int(np.argmax(u))]
motion=[['frame','joint','rightCm','upCm','forwardCm','lengthDeltaCm','speedPxPerFrame','accelPxPerFrame2','localRotationStepDeg','localTwistStepDeg']]
summary=[['joint','lengthErrorCm','lockErrorPx']+[m+j for m in ('speed','accel','rotation','twist') for j in ['Median','Max','Frame']]]
for k in K[1:]:
 par=N[k]['parent'];length=abs(norm(P[k]-P[par])/S-N[k]['lengthCm'])
 locked=max(norm(P[k][f]-fixed[0][k]) for f in locks)
 vel=norm(step(P[k]));acc=norm(step(step(P[k])));acc[1]=0
 q=[Quaternion(Q[str(f)][k]) for f in range(T)]
 ang=[0];tw=[0]
 for u,v in zip(q,q[1:]):
  diff=u.inverted()@v
  ang.append(math.degrees(2*math.atan2(norm(np.array(diff)[1:]),abs(diff.w))))
  tw.append(abs(math.degrees(2*math.atan2(diff.y,diff.w))))
 summary.append([k,round(max(length),8),round(locked,7),*stats(vel),*stats(acc),*stats(ang),*stats(tw)])
 for f in range(T):motion.append([f,k,*np.round(P[k][f]/S,7),round(length[f],8),*np.round([vel[f],acc[f],ang[f],tw[f]],5)])
write(D/'continuity.csv',motion);write(D/'summary.csv',summary)
print('length, lock',np.max([r[1:3] for r in summary[1:]],axis=0))
for i in [4,7,10,13]:print([(r[0],r[i:i+2]) for r in sorted(summary[1:],key=lambda r:-r[i])[:3]])

for s in ['.R','.L']:
 for k in ['heelFloor','ballFloor']:
  print(k+s,abs(P[k+s][:,1]).max(),norm(P[k+s]-P[k+s][0]).max())
 print('knee forward',min(P['knee'+s][:,2]-(P['hip'+s][:,2]+P['ankle'+s][:,2])/2))
import struct
# Sheet coordinates: floor centre x, crown and floor rows, chin, visible cuff, near side.
views={
13:[[351,13,710,378,122,350,347],[847,13,712,860,122,807,345],[1325,13,712,1310,122,1366,345],[1821,12,710,1795,122,1820,347]],
24:[[376,17,710,409,130,397,348],[837,16,712,851,130,828,349],[1334,16,712,1321,130,1352,349],[1795,17,710,1762,130,1772,348]],
37:[[205,25,858,348,180,246,397],[630,23,861,714,179,624,393],[1144,23,861,1060,179,1150,393],[1568,25,858,1427,180,1528,397]],
58:[[352,13,710,463,139,384,325],[820,15,712,890,139,817,323],[1353,15,712,1281,139,1355,323],[1820,13,710,1708,139,1788,325]]}
B=D/'../../artwork/bow-v3'
extra={
'N0015':[[204,14,498,279,96,225,245],[521,14,499,575,97,515,245],[927,14,499,873,97,933,245],[1244,14,498,1169,96,1223,245]],
'N0139':[[218,551,1050,268,630,235,783],[532,551,1050,563,632,517,782],[916,551,1050,885,632,931,782],[1230,551,1050,1180,630,1213,783]],
'N0223':[[156,633,934,180,685,164,785],[470,633,934,485,686,456,784],[783,633,934,768,686,797,784],[1097,633,934,1073,685,1089,785]],
'N0016':[[155,947,1247,187,1000,162,1100],[469,947,1247,489,1002,452,1100],[784,947,1247,764,1002,801,1100],[1098,947,1247,1066,1000,1091,1100]]}
# Approximate lower jaw readings in each cropped diagonal image.
ids=[r['id'] for r in read(B/'crops.csv') if r['angle']=='45']
jaw=dict(zip(ids,[
(59,42,61),(58,42,60),(58,42,61),(57,42,63),
(61,39,62),(63,37,61),(67,33,65),(68,32,69),
(60,40,69),(63,37,70),(63,37,74),(64,36,81),
(85,15,69),(85,15,72),(86,14,78),(86,14,78),
(86,14,73),(86,14,73),(86,14,75),(86,14,75),
(77,23,71),(77,23,71),(79,21,70),(79,21,68),
(76,24,73),(74,26,68),(72,28,63),(64,36,59),
(89,60,62),(89,60,62),(89,60,63)]))
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
sheets=[];summ=[['frame','id','views','crownDelta','waistDelta','rightCuff','leftCuff']]
for i,(r,mr) in enumerate(zip(read(A/'front.csv'),m)):
 id=r['id'];f=int(r['frame']);key=id in extra or id in ['N0270','N0271','N0272','N0273']
 info=dict(id=id,f=f,views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  targets={};path=None;kind='推定投影'
  if id=='N0278':
   v=next(q for q in v6['views'] if q['angle']==a)
   path='../../skeleton/common-v6/'+v['src'];cx,top,sc=v['cx'],v['top'],v['scale'];kind='待機'
   for k,(x,y,*_) in v['obs'].items():targets[k]=[(x-cx)/sc,(y-top)/sc]
  elif a==0:
   path=r['path'];cx=float(mr['cx']);sc=float(mr['scale']);top=float(mr['floor'])-930*sc;kind='正面'
   targets={'wrist.R':[-float(mr['wristR']),float(mr['handY'])],'wrist.L':[float(mr['wristL']),float(mr['handY'])]}
  elif key:
   h=[0,1,None,2,3][j];cx,t,b,x,y,u,w=extra[id][h] if id in extra else views[f][h]
   sc=(b-t)/(930-float(mr['top']));top=b-sc*930
   targets={'chin':[(x-cx)/sc,(y-top)/sc],'wrist.R' if a>0 else 'wrist.L':[(u-cx)/sc,(w-top)/sc]}
   if id in extra:
    cx-=round((1448 if id in ('N0015','N0139') else 1254)*h/4);top-=[0,543,627,941][list(extra).index(id)]
   else:cx-=h*(443 if f==37 else 543)
   path=('art/'+id+'-%d.png'%a) if id in extra else '../bow-v1/art/F%03d-%s.png'%(f,['right90','right45','left45','left90'][h]);kind='追加'
  else:
   path=f'art/{id}-{a}.png'
   cx,top,sc,targets=locate(image(B/path),a,float(mr['top']))
   if abs(a)==45:
    x1,x2,y=jaw[id]
    targets['chin']=[(106+(x1 if a>0 else x2)-cx)/sc,(y-top)/sc]
   kind='追加v3'
  if id in extra and a:path='../bow-v2/'+path
  if path:
   data0=(B/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
   if a==0:assert sha==r['hash']
   if id=='N0278':assert sha==v['sha256']
  else:cx=top=0;sc=1;sha=''
  manifest.append([id,f,round(f/30,3),f+198,round((f+198)/30,3),kind,a,path or '',sha,cx,top,sc])
  coords=[];xy={};diff={}
  for k in K:
   val=proj(P[k][f],a);xy[k]=val;par=N[k]['parent']
   uv=targets.get(k);flag=-1;err=''
   if uv:
    err=round(norm(val-uv),3);flag=int(err>10);diff[k]=err
   if a==0 and k in ['waist','crown'] and id!='N0278':
    uv=[val[0],float(mr['top' if k=='crown' else 'waist'])];err=round(abs(val[1]-uv[1]),3);flag=int(err>10);diff[k]=err
   errors.append([f,id,a,k,*np.round(val,3),*(np.round(uv,3) if uv else ['','']),err,('height' if k in ['waist','crown'] else kind) if uv else ''])
   coords.append([*np.round(val,3),flag]+(list(np.round(uv,3)) if uv else []))
   if par and par!='floor':lines.append([i,a,*np.round(val,3),*np.round(xy[par],3),N[k]['group'],flag])
  if not a:summ.append([f,id,5,*[diff.get(k,'') for k in ['crown','waist','wrist.R','wrist.L']]])
  info['views'].append(dict(path='../../artwork/bow-v3/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(B/'views.csv',manifest)
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')
