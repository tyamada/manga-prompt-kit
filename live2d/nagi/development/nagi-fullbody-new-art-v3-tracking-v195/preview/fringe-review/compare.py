from pathlib import Path
import numpy as np,csv
p=Path(__file__).resolve().parent
prev=p.parents[2]/p.parents[1].name.replace('195','194')/'preview/fringe-review'
def load(d,f):
 with (d/f).open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def val(a,k):return np.array([float(z[k] or 'nan') for z in a])
def save(f,head,rows):
 with (p/f).open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(head)
  for row in rows:w.writerow([x if isinstance(x,(str,int)) else round(float(x),3) if np.isfinite(x) else '' for x in row])
r=[]
data=[load(d,'pairs.csv') for d in (prev,p)]
steps=[load(d,'fringe.csv') for d in (prev,p)]
matches=[]
for i,name in enumerate(['長い中央','短い左外','短い左内','短い右']):
 same=[]
 for a in data:
  d={}
  for z in a[i::4]:
   if z['F']==z['原画F'] and z['F']!='96':d.setdefault(int(z['F']),z)
  same.append(list(d.values()))
 for metric in ['先端X','先端Y','幅Y240','幅Y251','最暗境界%']:
  art=val(same[0],'原画'+metric)
  for kind in ['圧縮前','動画']:
   a,b=[val(u,kind+metric) for u in same]
   valid=np.isfinite(a+b+art)
   if not valid.any():continue
   t,x,y=[j[valid] for j in [art,a,b]]
   r.append([name,metric,kind,len(t),np.median(t),np.median(x),np.median(y),np.median(x-t),np.median(y-t),np.mean(abs(x-t)),np.mean(abs(y-t)),np.sum(abs(x-t)>abs(y-t)),np.sum(abs(x-t)<abs(y-t))])
 for n in range(97):
  row=[n,n/30,name]
  for field in ['先端X','先端Y','幅Y240','幅Y251']:
   for d in steps:
    z=d[n*4+i];row.extend(z[tag+field] for tag in ['圧縮前','圧縮前の前コマ差','圧縮前の次への差'])
  matches.append(row)
save('versions.csv',['部位','指標','映像','共通時刻','原画中央値','v194中央値','v195中央値','v194差中央値','v195差中央値','v194平均絶対差','v195平均絶対差','改善数','悪化数'],r)
save('timeline.csv',['F','秒','部位']+[k+v+t for k in ['先端X','先端Y','幅Y240','幅Y251'] for v in ['v194','v195'] for t in ['値','前から','次へ']],sorted(matches))
