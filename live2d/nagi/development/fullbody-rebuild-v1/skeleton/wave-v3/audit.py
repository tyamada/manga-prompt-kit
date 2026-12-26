import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from landmarks import locate
D=Path(__file__).resolve().parent
B=D/'../../artwork/wave-v3'
import runpy
previous=runpy.run_path(str(D/'../wave-v2/landmarks.py'))['locate']
old={(r['id'],int(r['angle'])):r for r in read(B/'../wave-v2/crops.csv')}
crops={(r['id'],int(r['angle'])):r for r in read(B/'crops.csv')}
initial=not (D/'motion.json').exists()
data=json.loads(((D/'../wave-v1' if initial else D)/'motion.json').read_text())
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
views={
8:[(105,8,386,126,180),(302,7,386,255,179),(499,7,386,450,179),(697,8,386,658,180)],
29:[(106,5,390,108,140),(302,5,390,281,140),(493,5,390,459,141),(692,5,390,None,None)],
46:[(109,10,388,137,100),(296,10,389,279,101),(504,10,389,461,102),(691,10,388,662,102)],
51:[(96,11,384,130,117),(296,11,384,280,118),(500,11,384,458,116),(705,11,384,668,116)]}
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
sheets=[];summ=[['frame','id','views','crownDelta','waistDelta','rightCuff','rightElbow']]
for i,(r,mr) in enumerate(zip(read(A/'front.csv'),m)):
 id=r['id'];f=int(r['frame']);key=id in ['N0283','N0284','N0285','N0286']
 info=dict(id=id,f=f,sec=float(r['seconds']),views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  targets={};path=None;kind='推定投影'
  if id=='N0278':
   v=next(q for q in v6['views'] if q['angle']==a)
   path='../../skeleton/common-v6/'+v['src'];cx,top,sc=v['cx'],v['top'],v['scale'];kind='待機'
   for k,(x,y,*_) in v['obs'].items():targets[k]=[(x-cx)/sc,(y-top)/sc]
  elif a==0:
   path=r['path'];cx=float(mr['cx']);sc=float(mr['scale']);top=float(mr['floor'])-930*sc;kind='正面'
   targets={'wrist.R':[-mr['wx'],mr['wy']],'elbow.R':[-mr['ex'],mr['ey']]}
  elif key:
   h=[0,1,None,2,3][j];cx,t,b,x,y=views[f][h]
   sc=(b-t)/930
   if x:targets={'wrist.R':[(x-cx)/sc,(y-t)/sc]}
   top=t*1774/800;cx=cx*1774/800-round(h*1774/4);sc*=1774/800
   path='art/F%03d-%s.png'%(f,['right90','right45','left45','left90'][h]);kind='追加'
  else:
   path=f'art/{id}-{a}.png';kind='追加v2'
   if (id,a) in crops:
    kind='追加v3';cx,top,sc,targets=locate(B/path,crops[id,a],a)
   else:
    path='../wave-v2/'+path;cx,top,sc,targets=previous(B/path,old[id,a],a)
  if kind not in ('追加v2','追加v3'):path='../wave-v1/'+path
  if path:
   data0=(B/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
   if a==0:assert sha==r['hash']
   if id=='N0278':assert sha==v['sha256']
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
   if k.startswith('knee.') and kind in ('追加v2','追加v3') and uv:
    uv=[uv[0],val[1]];err=round(abs(val[0]-uv[0]),3);flag=int(err>10)
   errors.append([f,id,a,k,*np.round(val,3),*(np.round(uv,3) if uv else ['','']),err,('horizontal' if k.startswith('knee.') and kind in ('追加v2','追加v3') else 'height' if k in ['waist','crown'] else kind) if uv else ''])
   coords.append([*np.round(val,3),flag]+(list(np.round(uv,3)) if uv else []))
   if par and par!='floor':lines.append([i,a,*np.round(val,3),*np.round(xy[par],3),N[k]['group'],flag])
  if not a:summ.append([f,id,5 if path else 0,*[diff.get(k,'') for k in ['crown','waist','wrist.R','elbow.R']]])
  info['views'].append(dict(path='../../artwork/wave-v3/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(B/'views.csv',manifest)
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')

write(D/'observations.csv',[[errors[0][i] for i in (0,1,2,3,6,7)]]+[[r[i] for i in (0,1,2,3,6,7)] for r in errors[1:] if r[3] in ('elbow.R','wrist.R') and r[6]!=''])
