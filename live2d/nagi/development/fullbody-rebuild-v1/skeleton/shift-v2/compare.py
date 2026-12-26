from pathlib import Path
import csv,math,hashlib,itertools
D=Path(__file__).resolve().parent
A=D/'../../artwork/shift-v2'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
V=read(A/'views.csv')
assert len(V)==195 and len(set(r['id'] for r in V))==38
assert len(set(r['hash'] for r in V if r['class']=='追加v2'))==len(read(A/'crops.csv'))==140
for r in V:assert hashlib.sha256((A/r['path']).read_bytes()).hexdigest()==r['hash']
p=read(D/'projection.csv')
assert len(p)==195*110
T=sorted(set(int(r['frame']) for r in p))
assert len(T)==37
q={}
for r in p:
 if r['difference']:
  q.setdefault((int(r['frame']),r['angle'],r['joint']),[]).append(r)
res=[]
for (t,a,k),rr in q.items():
 if t==102:continue
 u=T[T.index(t)+1]
 for l,r in itertools.product(rr,q.get((u,a,k),[])):
  def diff(axis):return float(r[axis])-float(l[axis])
  x,y=diff('x'),diff('y');i,j=diff('readX'),diff('readY')
  if k in ('crown','waist'):x=i=0
  res.append([t,u,l['id'],r['id'],a,k,round(math.hypot(i,j)/(u-t),3),round(math.hypot(x,y)/(u-t),3),round(math.hypot(i-x,j-y)/(u-t),3)])
with (D/'intervals.csv').open('w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h,lineterminator='\n');w.writerow(['start','end','from','to','angle','joint','artStep','boneStep','vectorGapPerFrame']);w.writerows(res)
for row in sorted(res,key=lambda r:-r[-1])[:8]:print(row)
log=read(D/'outline.csv')
assert len(log)==195*109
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
 table.append(f"| [{f/30:.3f}]({link}) | {f} | {id} | {r['crownDelta']} | {peak('chin')} | {peak('wrist.')} |")
(D/'times.md').write_text('# 左右の重心移動の5方向照合 v2　時刻別の差\n\n秒を選ぶと重ね合わせを表示。単位は身長930 px換算。頭頂は正面の高さ差、顎・手首は追加方向の最大平面距離。待機は共通v6の観測点、他は袖口を手首の近似に使用。\n\n| 秒 | F | 原画 | 頭頂 | 顎 | 手首 |\n|---:|---:|---|---:|---:|---:|\n'+'\n'.join(table)+'\n',encoding='utf8')
