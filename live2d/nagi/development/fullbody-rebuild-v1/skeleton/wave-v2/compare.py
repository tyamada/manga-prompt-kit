from pathlib import Path
import csv,math,hashlib,itertools
D=Path(__file__).resolve().parent
A=D/'../../artwork/wave-v2'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
V=read(A/'views.csv')
assert len(V)==220 and len(set(r['id'] for r in V))==43
assert len(set(r['hash'] for r in V if r['class']=='追加v2'))==len(read(A/'crops.csv'))==152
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
(D/'times.md').write_text('# あいさつ v2　指定時刻別の投影差\n\n動作内秒を選ぶと5方向の重ね合わせを表示。身長930 px換算。追加方向は読み取れた右手首と右肘の最大差。待機は共通v6の観測点。— は観測なし。\n\n| 秒 | F | 原画 | 正面右手首 | 正面右肘 | 他方向の右手首 | 他方向の右肘 |\n|---:|---:|---|---:|---:|---:|---:|\n'+'\n'.join(table)+'\n',encoding='utf8')

import statistics
for name in ('summary.csv','continuity.csv','frames.csv'):
 original=read(D/'../wave-v1'/name)
 rows=read(D/name)
 if name=='frames.csv':
  for row in original:row['views']='5'
 assert original==rows,name
for x,y in zip(V,read(A/'../wave-v1/views.csv')):
 if y['hash']:assert x['hash']==y['hash']
print(len(res),'pairs')
for a in ['90','45','0','-45','-90']:
 z=[float(r['difference']) for r in p if r['angle']==a and r['joint']=='wrist.R' and r['difference']]
 print(a,len(z),statistics.median(z),max(z))
