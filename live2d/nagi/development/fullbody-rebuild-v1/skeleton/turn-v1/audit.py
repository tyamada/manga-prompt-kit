import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
data=json.loads((D/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
bpy.ops.wm.open_mainfile(filepath=str(D/'Turn-v1.blend'))
obj=bpy.context.scene.objects['Nagi169_Turn_v1']
for frame in range(T):
 bpy.context.scene.frame_set(frame)
 for k in K[1:]:
  b=obj.pose.bones[k].tail
  assert norm(P[k][frame]-np.array([b.x,b.z,b.y])*100*S)<.001
  assert abs(P[k][frame,1]-rest[k][1])<.001
Q=data['localWXYZ']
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
# x coordinates in 800-wide contact image, listed in camera order.
# right eye, left eye, nose, mouth, chin. Zero = occluded.
side={
23:[[118,141,142,135,134],[298,328,318,317,317],[0,473,454,462,465],[0]*5],
26:[[118,141,142,135,134],[298,328,318,317,317],[0,473,454,462,465],[0]*5],
47:[[134,0,152,145,141],[313,337,338,325,322],[466,492,462,477,481],[0,667,646,655,660]],
72:[[0]*5,[328,0,345,338,334],[483,514,498,498,498],[659,688,658,668,673]]}
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
sheets=[];summ=[['frame','id','views',*features]]
for i,r in enumerate(rows):
 id=r['id'];f=int(r['frame']);key=f in side
 info=dict(id=id,f=f,views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  targets={};path=None;kind='推定投影'
  if id=='N0278':
   v=next(q for q in v6['views'] if q['angle']==a)
   path='../../skeleton/common-v6/'+v['src'];cx,top,sc=v['cx'],v['top'],v['scale'];kind='待機'
   for k,(x,y,*_) in v['obs'].items():targets[k]=[(x-cx)/sc,(y-top)/sc]
  elif a==0:
   path=r['path'];w=struct.unpack('>I',(A/path).read_bytes()[16:20])[0]
   cx,top,sc,targets=front(i,w);kind='正面'
  elif key:
   h=[0,1,None,2,3][j];path=f'art/{id}-{a}.png';kind='追加'
   fac=2172/800;t=5 if f==26 else 6
   sc=(241-t)*fac/339
   cx=([112,312,488,688][h]-200*h)*fac-proj(rest['waist'],a)[0]*sc
   top=t*fac
   targets={k:[((x-200*h)*fac-cx)/sc,(y-t)*fac/sc] for k,x,y in zip(features,side[f][h],[74,74,86,98,112]) if x}
  if path:
   data0=(A/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
   if a==0:assert sha==r['hash']
   if id=='N0278':assert sha==v['sha256']
  else:cx=top=0;sc=1;sha=''
  manifest.append([id,f,round(f/30,3),f+398,round((f+398)/30,3),kind,a,path or '',sha,cx,top,sc])
  coords=[];xy={};diff={}
  for k in K:
   val=proj(P[k][f],a);xy[k]=val;par=N[k]['parent']
   uv=targets.get(k);flag=-1;err=''
   if uv:
    err=round(norm(val-uv),3);flag=int(err>10);diff[k]=err
   errors.append([f,id,a,k,*np.round(val,3),*(np.round(uv,3) if uv else ['','']),err,('height' if k in ['waist','crown'] else kind) if uv else ''])
   coords.append([*np.round(val,3),flag]+(list(np.round(uv,3)) if uv else []))
   if par and par!='floor':lines.append([i,a,*np.round(val,3),*np.round(xy[par],3),N[k]['group'],flag])
  if not a:summ.append([f,id,5 if key or id=='N0278' else 1,*[diff.get(k,'') for k in features]])
  info['views'].append(dict(path='../../artwork/turn-v1/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(A/'views.csv',manifest)
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')
