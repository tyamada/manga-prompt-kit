import numpy as np,csv
from pathlib import Path
from collections import defaultdict
dst=Path(__file__).resolve().parent
def rows(n):
 with (dst/n).open(encoding='utf-8-sig')as f:return list(csv.reader(f))
data=rows('arms.csv')
groups=defaultdict(lambda:defaultdict(list))
for r in data[1:]:
 if r[-1]:
    for key in [r[3],'全体']:
        groups[(r[1],r[6],r[7],key)][r[0]].append([float(x) for x in r[-6:]])
summary=[['動作','側','部位','基準','評価コマ',*data[0][-6:],'最大終点差F','最大終点差']]
for k,d in groups.items():
 arr=np.array([np.nanmean(x,0) for x in d.values()])
 summary.append([*k,len(arr),*np.nanmean(arr,0).round(2),list(d)[arr[:,1].argmax()],arr[:,1].max()])
 if k[-1]=='指定' and k[1]=='左':print(*summary[-1])
with (dst/'summary.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(summary)
g=defaultdict(list)
for r in rows('turn.csv')[1:]:g[r[0]].append(list(map(float,r[4:])))
print(len(g),np.mean([np.mean(v,0)for v in g.values()],0))
print('frames',len(set(r[0] for r in data[1:])))
print('missing',[(r[0],r[4],r[6]) for r in data[1:] if r[7]=='手' and not r[-1] and r[8]=='全身'][:18])
