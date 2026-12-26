import csv,math,statistics
from pathlib import Path
from collections import defaultdict
def read(p):
 with open(p,encoding='utf-8-sig') as h:return list(csv.DictReader(h))
frames=read('frames.csv')
views=read('../../artwork/mouth-v5/views.csv')
assert len(views)==180 and len(set(v['hash'] for v in views if v['class']=='追加'))==84
points=defaultdict(dict)
facial=('eye.R','eye.L','chin','mouth','upperLid.R','upperLid.L')
for p in read('projection.csv'):
 if p['difference'] and p['joint'] in facial:
  points[int(p['frame']),p['id'],p['angle']][p['joint']]=complex(float(p['readX'])-float(p['x']),float(p['readY'])-float(p['y']))
slots=defaultdict(list)
angles=['90','45','0','-45','-90']
md=['# 口の開閉 v5　目・まぶたと口・顎先の投影差','', '各欄は読めた点の最大差（身長930 px換算）。— は観測なし。リンク先は5方向の重ね合わせ。','','秒 | 原画 | 右側 | 右前 | 正面 | 左前 | 左側','---|---|---|---|---|---|---']
for r in frames:
 f=int(r['frame']);i=r['id'];slots[f].append(i)
 row=[f'{f/30:.3f}',f'[{i}](preview/F{f:03}-{i}.jpg)']
 for a in angles:
  q=points[f,i,a]
  row.append(f'{max(map(abs,q.values())):.1f}' if q else '—')
 md.append(' | '.join(row))
Path('times.md').write_text(chr(10).join(md)+chr(10),encoding='utf8')
ts=sorted(slots);out=[]
for f,g in zip(ts,ts[1:]):
 for i in slots[f]:
  for j in slots[g]:
   if i!=j and i in slots[g] and j in slots[f]:continue
   for a in angles:
    u,v=points[f,i,a],points[g,j,a]
    for k in sorted(u.keys()&v.keys()):
     d=v[k]-u[k]
     out.append([f,g,i,j,a,k,round(d.real,3),round(d.imag,3),round(abs(d)/(g-f),3)])
with open('intervals.csv','w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h,lineterminator=chr(10));w.writerow('from to id1 id2 angle joint dxGap dyGap gapPerFrame'.split());w.writerows(out)
print(len(ts),len(out))
for a in angles:
 d=[(round(abs(z),2),f,i,k) for (f,i,b),v in points.items() if a==b for k,z in v.items()]
 print(a,len(d),sum(x[0]>10 for x in d),round(statistics.median(x[0] for x in d),2),sorted(d,reverse=True)[:2])
 print(max((r for r in out if r[4]==a),key=lambda r:r[-1]))
q=read('outline.csv')
print(len(q),sorted([(float(p['outsidePx']),p['id'],p['angle'],p['joint']) for p in q],reverse=True)[:6])
