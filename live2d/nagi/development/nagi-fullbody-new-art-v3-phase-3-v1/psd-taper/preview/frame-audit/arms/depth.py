from pathlib import Path
from collections import defaultdict
import csv,math,statistics as st
dst=Path(__file__).resolve().parent
def read(path):
 with path.open(encoding='utf-8-sig') as f:
    return [r for r in csv.DictReader(f) if r['部位']=='前腕']
def save(name,rows):
 with (dst/name).open('w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f,lineterminator='\n').writerows(rows)
old=read(dst.parents[3]/'psd-sleeve-depth/preview/frame-audit/arms/arms.csv')
new=read(dst/'arms.csv')
assert len(old)==len(new)==1934
L=st.mean(float(r['原画長さ']) for r in new[:2])
def z(l,p):
 return math.sqrt(max(0,l*l-p*p))
def estimate(p):
 if not p:return ['']*6
 p=float(p)
 low,high=z(.95*L,p+6),z(1.05*L,max(0,p-6))
 if p>L:return [p,'','',round(low,1),round(high,1),'基準超過']
 return [p,round(z(L,p),1),round(math.degrees(math.acos(p/L)),1),round(low,1),round(high,1),'平行も可能' if low==0 else '短縮あり']
labels=['F','動作','動作秒','種別','原画F','原画','画面側']
rows=[labels+[s+k for s in ('原画','前版','今回') for k in ('投影長','奥行き絶対値','面外角','下限例','上限例','判定')]+['奥行き絶対差前','奥行き絶対差後']]
groups=defaultdict(lambda:defaultdict(list))
for r,t in zip(new,old):
 assert all(r[k]==t[k] for k in labels)
 a,b,c=estimate(r['原画長さ']),estimate(t['動画長さ']),estimate(r['動画長さ'])
 delta=[abs(a[1]-m[1]) if a[1]!='' and m[1]!='' else '' for m in (b,c)]
 rows.append([r[k] for k in labels]+a+b+c+[round(x,1) if x!='' else '' for x in delta])
 if r['種別']=='指定' and '' not in delta:
    groups[r['動作'],r['画面側']][r['F']].append([a[1],b[1],c[1],*delta])
save('depth.csv',rows)
stat=[['動作','画面側','同時刻有効コマ','原画奥行き','前版奥行き','今回奥行き','絶対差前','絶対差後']]
def mean(seq):return [st.mean(x) for x in zip(*seq)]
for k,g in groups.items():
 stat.append([*k,len(g),*[round(v,2) for v in mean([mean(a) for a in g.values()])]])
 print(*stat[-1])
save('depth-summary.csv',stat)
print('reference',L,'frames',len(set(r['F'] for r in new)))
