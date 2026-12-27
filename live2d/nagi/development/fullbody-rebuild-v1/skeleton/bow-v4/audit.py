import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))

from solve import *
from landmarks import locate
D=Path(__file__).resolve().parent
data=json.loads((D/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
Q=data['localWXYZ']
bpy.ops.wm.open_mainfile(filepath=str(D/'Bow-v4.blend'))
scene=bpy.context.scene;rig=scene.objects['Nagi169_Bow_v4']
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
B=D/'../../artwork/bow-v4'
old=read(B/'../bow-v3/views.csv')
obs={}
for z in read(D/'../bow-v3/projection.csv'):
 if z['difference']:obs.setdefault((z['id'],int(z['angle'])),{})[z['joint']]=[float(z['readX']),float(z['readY'])]
crops={(r['id'],int(r['angle'])):r for r in read(B/'crops.csv')}
jaw=dict(zip([k for k,a in crops if a==45],[
(572,879,79),(571,879,444),(573,876,815),
(504,750,70),(504,750,383),(504,750,696),(504,750,1010),
(522,735,71),(521,736,383),(521,736,696),(521,736,1009),
(487,767,64),(486,768,371),(484,770,684),(482,772,997)]))
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
sheets=[];summ=[['frame','id','views','crownDelta','waistDelta','rightCuff','leftCuff']]
for i,(r,mr) in enumerate(zip(read(A/'front.csv'),m)):
 id=r['id'];f=int(r['frame']);key=id in jaw
 info=dict(id=id,f=f,views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  prev=old[i*5+j];assert prev['id']==id and int(prev['angle'])==a
  if (id,a) in crops:
   path=f'art/{id}-{a}.png'
   cx,top,sc,targets=locate(image(B/path),a,float(mr['top']))
   if abs(a)==45:
    row=crops[id,a];x1,x2,y=jaw[id]
    targets['chin']=[((x1 if a>0 else x2)-int(row['x'])-cx)/sc,(y-int(row['y'])-top)/sc]
   kind='追加v4'
  else:
   path='../bow-v3/'+prev['path'];cx,top,sc=map(float,[prev['cx'],prev['top'],prev['scale']])
   targets=obs[id,a].copy();kind=prev['class']
  if path:
   data0=(B/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
   if a==0:assert sha==r['hash']
   if (id,a) not in crops:assert sha==prev['hash']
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
  info['views'].append(dict(path='../../artwork/bow-v4/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(B/'views.csv',manifest)
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')
