import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parent.parent/'shift-v1'))
from solve import *
from landmarks import locate
D=Path(__file__).resolve().parent
A=D/'../../artwork/shift-v5'
old=read(A/'../shift-v4/views.csv')
import bpy
bpy.ops.wm.open_mainfile(filepath=str(D/'Shift-v5.blend'))
obj=bpy.context.scene.objects['Nagi169_Shift_v5']
data=json.loads((D/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
for f in range(T):
 bpy.context.scene.frame_set(f)
 for k in K[1:]:
  b=obj.pose.bones[k].tail
  assert norm(P[k][f]-np.array([b.x,b.z,b.y])*100*S)<.001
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
new={(o['id'],int(o['angle'])):o for o in read(A/'crops.csv')}
obs={}
for o in read(D/'../shift-v4/projection.csv'):
 if o['difference']:obs.setdefault((o['id'],int(o['angle'])),{})[o['joint']]=[float(o['readX']),float(o['readY'])]
for o in read(D/'../shift-v4/knees.csv'):
 obs[o['id'],int(o['angle'])]['kneeMid']=[float(o['silhouetteX']),628]
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
knees=[['frame','id','angle','projectedX','silhouetteX','absDelta']]
sheets=[];summ=[['frame','id','views','crownDelta','waistDelta','rightCuff','leftCuff']]
for i,(r,mr) in enumerate(zip(read(A/'../shift-v1/front.csv'),m)):
 id=r['id'];f=int(r['frame']);key=id in ['N0280','N0282']
 info=dict(id=id,f=f,views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  targets={};path=None;kind='推定投影'
  prev=old[i*5+j]
  if (id,a) in new:
   row=new[id,a];kind='追加v5';path=f'art/{id}-{a}.png'
   cx,top,sc,targets=locate(image(A/path),a,float(mr['top']))
   targets['chin']=[(float(row['chinX'])-float(row['x'])-cx)/sc,(float(row['chinY'])-top)/sc]
  else:
   path='../shift-v4/'+prev['path'];kind=prev['class']
   cx,top,sc=map(float,[prev['cx'],prev['top'],prev['scale']])
   targets=obs.get((id,a),{}).copy()
  if path:
   data0=(A/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
   assert prev['id']==id and int(prev['angle'])==a
   if kind!='追加v5':assert prev['hash']==sha
   if a==0:assert sha==r['hash']

  else:cx=top=0;sc=1;sha=''
  manifest.append([id,f,round(f/30,3),f+287,round((f+287)/30,3),kind,a,path or '',sha,cx,top,sc])
  if 'kneeMid' in targets:
   x0=proj((P['knee.R'][f]+P['knee.L'][f])/2,a)[0];x1=targets.pop('kneeMid')[0]
   knees.append([f,id,a,*np.round([x0,x1,abs(x0-x1)],3)])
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
  info['views'].append(dict(path='../../artwork/shift-v5/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'knees.csv',knees)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(A/'views.csv',manifest)
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')
