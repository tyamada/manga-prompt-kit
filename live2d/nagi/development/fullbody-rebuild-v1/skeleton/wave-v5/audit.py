import posixpath
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from landmarks import locate
D=Path(__file__).resolve().parent
B=D/'../../artwork/wave-v5'
crops={(r['id'],int(r['angle'])):r for r in read(B/'crops.csv')}
kept=read(B/'../wave-v4/views.csv')
obs=read(D/'../wave-v4/projection.csv')
initial=not (D/'motion.json').exists()
data=json.loads(((D/'../wave-v4' if initial else D)/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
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
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
sheets=[];summ=[['frame','id','views','crownDelta','waistDelta','rightCuff','rightElbow']]
for i,(r,mr) in enumerate(zip(read(A/'front.csv'),m)):
 id=r['id'];f=int(r['frame']);key=id in ['N0283','N0284','N0285','N0286']
 info=dict(id=id,f=f,sec=float(r['seconds']),views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  slot=5*i+j
  was=kept[slot]
  assert was['id']==id and int(was['angle'])==a
  if (id,a) in crops:
   path=f'art/{id}-{a}.png';kind='追加v5'
   cx,top,sc,targets=locate(B/path,crops[id,a],a)
  else:
   path=posixpath.normpath('../wave-v4/'+was['path']);kind=was['class']
   cx,top,sc=[float(was[k]) for k in ('cx','top','scale')]
   targets={r['joint']:[float(r['readX']),float(r['readY'])] for r in obs[slot*len(K):(slot+1)*len(K)] if r['difference']}
  # Full resolution front pixels, cuff centre, sleeve bend, middle finger.
  if a==0 and f in [39,41,44]:
   marks={39:((244,487),(346,503),(142,465)),41:((275,437),(351,520),(201,366)),44:((334,408),(362,510),(300,287))}
   for joint,(x,y) in zip(('wrist.R','elbow.R','middleTip.R'),marks[f]):targets[joint]=[(x-cx)/sc,(y-top)/sc]
  if path:
   data0=(B/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
   if a==0:assert sha==r['hash']
   if kind!='追加v5':assert sha==was['hash']
  else:cx=top=0;sc=1;sha=''
  manifest.append([id,f,r["seconds"],f+15,round(float(r["seconds"])+.5,3),kind,a,path or '',sha,cx,top,sc])
  coords=[];xy={};diff={}
  for k in K:
   val=proj(P[k][f],a);xy[k]=val;par=N[k]['parent']
   uv=targets.get(k);flag=-1;err=''
   if uv:
    err=round(norm(val-uv),3);flag=int(err>10);diff[k]=err
   if a==0 and k in ['waist','crown'] and id!='N0278':
    uv=[val[0],float(mr['top' if k=='crown' else 'waist'])];err=round(abs(val[1]-uv[1]),3);flag=int(err>10);diff[k]=err
   if k.startswith('knee.') and kind in ('追加v2','追加v3','追加v4','追加v5') and uv:
    uv=[uv[0],val[1]];err=round(abs(val[0]-uv[0]),3);flag=int(err>10)
   errors.append([f,id,a,k,*np.round(val,3),*(np.round(uv,3) if uv else ['','']),err,('horizontal' if k.startswith('knee.') and kind in ('追加v2','追加v3','追加v4','追加v5') else 'height' if k in ['waist','crown'] else kind) if uv else ''])
   coords.append([*np.round(val,3),flag]+(list(np.round(uv,3)) if uv else []))
   if par and par!='floor':lines.append([i,a,*np.round(val,3),*np.round(xy[par],3),N[k]['group'],flag])
  if not a:summ.append([f,id,5 if path else 0,*[diff.get(k,'') for k in ['crown','waist','wrist.R','elbow.R']]])
  info['views'].append(dict(path='../../artwork/wave-v5/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(B/'views.csv',manifest)
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')

write(D/'observations.csv',[[errors[0][i] for i in (0,1,2,3,6,7)]]+[[r[i] for i in (0,1,2,3,6,7)] for r in errors[1:] if r[3] in ('elbow.R','wrist.R') and r[6]!=''])
