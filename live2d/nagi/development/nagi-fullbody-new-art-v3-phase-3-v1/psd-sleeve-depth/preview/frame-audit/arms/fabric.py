from pathlib import Path
import csv,statistics
d=Path(__file__).resolve().parent
def read(name):
 with (d/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
arc={(r[0],r[3]):r for r in read('roundness.csv')}
shape=read('sleeve-profile.csv')
assert len(arc)==1134 and len(shape)==1934
out=[['F','動作','動作秒','画面側','モデル面外角','袖口弧高','袖本体弧高','原画中央幅','動画中央幅','原画片側膨らみ','動画片側膨らみ','中央幅絶対差','膨らみ絶対差']]
for key,a in arc.items():
 if float(a[5])>=20:assert min(map(float,a[-2:]))>0
 cand=[r for r in shape if (r[0],r[6])==key and r[3]=='指定' and r[10] and r[14]]
 if not cand:continue
 mid,bulge=[statistics.mean(float(r[j])for r in cand) for j in (8,10)]
 m,b=map(float,[cand[0][12],cand[0][14]])
 out.append(a[:4]+[a[5],*a[8:]]+[round(n,3)for n in [mid,m,bulge,b,abs(mid-m),abs(bulge-b)]])
with (d/'fabric.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(out)
for low,hi in [(0,20),(20,40),(40,60),(60,91)]:
 data=[r for r in out[1:] if low<=float(r[4])<hi]
 print(low,len(data),'mean abs',*[round(statistics.mean(r[j] for r in data),2) for j in (-2,-1)],'over 3px',sum(r[-1]>3 for r in data))
print('largest side discrepancies')
for row in sorted(out[1:],key=lambda r:-r[-1])[:6]:print(row)
