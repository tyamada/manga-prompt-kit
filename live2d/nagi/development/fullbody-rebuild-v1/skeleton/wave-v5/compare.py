from pathlib import Path
import csv,math,hashlib,itertools
D=Path(__file__).resolve().parent
A=D/'../../artwork/wave-v5'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
V=read(A/'views.csv')
assert len(V)==220 and len(set(r['id'] for r in V))==43
assert len(set(r['hash'] for r in V if r['class']=='追加v5'))==len(read(A/'crops.csv'))>0
for r in V:assert hashlib.sha256((A/r['path']).read_bytes()).hexdigest()==r['hash']
p=read(D/'projection.csv')
assert len(p)==220*110
T=sorted(set(int(r['frame']) for r in p))
assert len(T)==39
q={}
for r in p:
 if r['difference']:
  q.setdefault((int(r['frame']),r['angle'],r['joint']),[]).append(r)
res=[]
for (t,a,k),rr in q.items():
 if t==81:continue
 u=T[T.index(t)+1]
 for l,r in itertools.product(rr,q.get((u,a,k),[])):
  def diff(axis):return float(r[axis])-float(l[axis])
  x,y=diff('x'),diff('y');i,j=diff('readX'),diff('readY')
  if k.startswith("knee."):y=j=0
  if k in ('crown','waist'):x=i=0
  res.append([t,u,l['id'],r['id'],a,k,round(math.hypot(i,j)/(u-t),3),round(math.hypot(x,y)/(u-t),3),round(math.hypot(i-x,j-y)/(u-t),3)])
with (D/'intervals.csv').open('w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h,lineterminator='\n');w.writerow(['start','end','from','to','angle','joint','artStep','boneStep','vectorGapPerFrame']);w.writerows(res)
for row in sorted(res,key=lambda r:-r[-1])[:8]:print(row)
log=read(D/'outline.csv')
assert len(log)==220*109
for name in ('shoulder','elbow','hip','knee','ankle','wrist','middleTip'):
 z=max((r for r in log if r['joint'].startswith(name+'.')),key=lambda r:float(r['outsidePx']))
 print(name,z)
table=[]
for r in read(D/'frames.csv'):
 f=int(r['frame']);id=r['id']
 def peak(k):
  v=[float(o['difference']) for o in p if o['id']==id and o['frame']==str(f) and o['angle']!='0' and o['joint'].startswith(k) and o['difference']]
  return round(max(v),1) if v else '—'
 link=f'preview/F{f:03}-{id}.jpg'
 assert (D/link).exists()
 sec=V[5*len(table)]['seconds']
 table.append(f"| [{float(sec):.3f}]({link}) | {f} | {id} | {r['rightCuff']} | {r['rightElbow']} | {peak('wrist.R')} | {peak('elbow.R')} |")
(D/'times.md').write_text('# あいさつ v5　指定時刻別の投影差\n\n動作内秒を選ぶと5方向の重ね合わせを表示。身長930 px換算。追加方向は読み取れた右手首と右肘の最大差。待機は共通v6の観測点。— は観測なし。\n\n| 秒 | F | 原画 | 正面右手首 | 正面右肘 | 他方向の右手首 | 他方向の右肘 |\n|---:|---:|---|---:|---:|---:|---:|\n'+'\n'.join(table)+'\n',encoding='utf8')

import statistics

old=D/'../wave-v4'
for x,y in zip(V,read(A/'../wave-v4/views.csv')):
 if x['class']!='追加v5':assert x['hash']==y['hash']
assert max(float(r['lengthErrorCm']) for r in read(D/'summary.csv'))<.0001
assert max(float(r['lockErrorPx']) for r in read(D/'summary.csv'))<.001
print(len(res),'pairs')
front={(r['frame'],r['joint']):(float(r['readX']),float(r['readY'])) for r in p if r['angle']=='0' and r['frame'] in ('39','41','44') and r['difference']}
def values(folder):
 a={}
 for r in read(folder/'projection.csv'):
  if r['difference'] and r['joint'] in ('wrist.R','elbow.R'):
   a[(int(r['frame']),r['id'],r['joint'],r['angle'])]=math.dist((float(r['x']),float(r['y'])),front[r['frame'],r['joint']]) if r['angle']=='0' and (r['frame'],r['joint']) in front else float(r['difference'])
 return a
x,y=values(old),values(D)
z=x.keys()&y.keys()
print('lost',x.keys()-y.keys())
def report(label,items):
 if not items:return
 print(label,len(items),*[round(statistics.mean(b[k] for k in items),2) for b in (x,y)],*[round(max(b[k] for k in items),2) for b in (x,y)])
ranges=[(8,16),(26,34),(39,44),(52,58)]
for lo,hi in ranges+[(0,81)]:
 for k in ('wrist.R','elbow.R'):
  report((lo,k),[r for r in z if lo<=r[0]<=hi and r[2]==k])
  report((lo,k,'front'),[r for r in z if lo<=r[0]<=hi and r[2]==k and r[3]=='0'])
with open('delta.csv','w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n');w.writerow(['frame','id','joint','angle','v4','v5','changePx'])
 for r in sorted(z):w.writerow([*r,x[r],y[r],round(y[r]-x[r],3)])
def pairs(folder):
 return {(int(r['start']),int(r['end']),r['from'],r['to'],r['angle'],r['joint']):float(r['vectorGapPerFrame']) for r in read(folder/'intervals.csv') if r['joint'] in ('elbow.R','wrist.R')}
x,y=pairs(old),pairs(D)
prev={(int(r['frame']),r['id'],r['joint']):r for r in read(old/'projection.csv') if r['angle']=='0'}
for k in x:
 t,u,i,j,a,name=k
 if a!='0' or not {39,41,44}.intersection((t,u)):continue
 def offset(f,id):
  r=prev[f,id,name]
  pt=front.get((str(f),name),(float(r['readX']),float(r['readY'])))
  return [float(r[axis])-v for axis,v in zip('xy',pt)]
 x[k]=math.dist(offset(t,i),offset(u,j))/(u-t)
with open('steps.csv','w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow(['start','end','from','to','angle','joint','v4','v5'])
 for k in sorted(x.keys()&y.keys()):w.writerow([*k,round(x[k],3),y[k]])
for lo,hi in ranges+[(0,81)]:report((lo,hi,'step'),[r for r in x.keys()&y.keys() if lo<=r[0] and r[1]<=hi])
