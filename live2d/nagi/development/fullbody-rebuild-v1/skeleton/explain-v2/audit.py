import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
data=json.loads((D/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
Q=data['localWXYZ']
def step(a):return np.diff(a,axis=0,prepend=a[:1])
def stats(u):return [round(float(np.median(u)),6),round(float(max(u)),6),int(np.argmax(u))]
motion=[['frame','joint','rightCm','upCm','forwardCm','lengthDeltaCm','speedPxPerFrame','accelPxPerFrame2','localRotationStepDeg','localTwistStepDeg']]
summary=[['joint','lengthErrorCm','lockErrorPx']+[m+j for m in ('speed','accel','rotation','twist') for j in ['Median','Max','Frame']]]
for k in K[1:]:
 par=N[k]['parent'];length=abs(norm(P[k]-P[par])/S-N[k]['lengthCm'])
 locked=max(norm(P[k][f]-fixed[int(f==25)][k]) for f in locks)
 vel=norm(step(P[k]));acc=norm(step(step(P[k])));acc[1]=0
 q=[Quaternion(Q[str(f)][k]) for f in range(T)]
 ang=[0];tw=[0]
 for u,v in zip(q,q[1:]):
  diff=u.inverted()@v
  ang.append(math.degrees(2*math.atan2(norm(np.array(diff)[1:]),abs(diff.w))))
  tw.append(abs(math.degrees(2*math.atan2(diff.y,diff.w))))
 summary.append([k,round(max(length),8),round(locked,7),*stats(vel),*stats(acc),*stats(ang),*stats(tw)])
 for f in range(T):motion.append([f,k,*np.round(P[k][f]/S,7),round(length[f],8),*np.round([vel[f],acc[f],ang[f],tw[f]],5)])
write('continuity',motion);write('summary',summary)
print('length, lock',np.max([r[1:3] for r in summary[1:]],axis=0))
for i in [4,7,10,13]:print([(r[0],r[i:i+2]) for r in sorted(summary[1:],key=lambda r:-r[i])[:3]])
for k in ['wrist.R','middleTip.R','elbow.R','shoulder.R','head','knee.R','wrist.L','palm.R']:print(next(r for r in summary if r[0]==k))
for s in ['.R','.L']:
 for k in ['heelFloor','ballFloor']:
  print(k+s,abs(P[k+s][:,1]).max(),norm(P[k+s]-P[k+s][0]).max())
 print('knee forward',min(P['knee'+s][:,2]-(P['hip'+s][:,2]+P['ankle'+s][:,2])/2))
readings={(r['id'],int(r['angle']),r['joint']):r for r in records}
table=[['frame','id','angle','joint','rawX','rawY','displayX','displayY','observedX','observedY','visibility','method','tolerance','rawError','displayError','over']]
sheets=[];points=[['slot','angle','x','y','parentX','parentY','type','flag']];sums=[['id','frame','count','medianPx','maxPx','joint','angle','over','left45Count','left45Max','unmeasured']]
for i,o in enumerate(obs):
 id=o['id'];f=int(o['frame']);batch=[];info={'id':id,'f':f,'views':[]}
 for v in views[i*5:i*5+5]:
  a=int(v['angle']);xy={};coords=[]
  for k in K:
   raw=proj(P[k][f],a);d=raw+delta(k,f,a);xy[k]=d
   r=readings.get((id,a,k));flag=-1
   if r:
    uv=np.array([float(r['x']),float(r['y'])]);err=norm(uv-d);flag=int(round(float(err),3)>float(r['width']))
    extra=[*np.round(uv,2),r['visibility'],r['method'],r['width'],round(norm(uv-raw),3),round(err,3),flag]
    batch.append((err,k,a,flag))
   else:extra=['','','未採点','projection','','','','']
   table.append([f,id,a,k,*np.round(raw,3),*np.round(d,3),*extra])
   typ=N[k]['group'];p=N[k]['parent']
   if p and p!='floor':points.append([i,a,*np.round(d,3),*np.round(xy[p],3),typ,flag])
   coords.append([*np.round(d,3),flag]+([*np.round(uv,2)] if r else []))
  import struct
  with (A/v['path']).open('rb') as handle:
   header=handle.read(24);assert header[1:4]==b'PNG'
   width,height=struct.unpack('>II',header[16:24])
  info['views'].append(dict(w=width,h=height,path='../../artwork/explain-v3/'+v['path'],angle=a,cx=float(v['cx']),top=float(v['top']),s=float(v['scale']),points=coords))
 sheets.append(info)
 worst=max(batch);held=[b[0] for b in batch if b[2]==-45]
 sums.append([id,f,len(batch),round(np.median([b[0] for b in batch]),2),round(worst[0],2),*worst[1:3],sum(b[3] for b in batch),len(held),round(max(held),2),5*len(K)-len(batch)])
write('projection',table);write('frames',sums);write('lines',points)
for a in [None,90,45,0,-45,-90]:
 rr=[r for r in table[1:] if r[-1]!='' and (a==None or r[2]==a)]
 print(a,len(rr),sum(r[-1] for r in rr),np.median([r[-2] for r in rr]),max(rr,key=lambda r:r[-2])[:4],max(r[-2] for r in rr))
seq=dict(sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
old=json.loads((D/'../explain-v1/motion.json').read_text())['positions']
seq['old']=[np.round([np.array(old[k][f])*S for k in K],4).tolist() for f in range(T)]
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')
