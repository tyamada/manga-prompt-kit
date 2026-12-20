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
prev=dst.parents[3]/'psd-sleeve-depth/preview/frame-audit/arms'
before={tuple(r[:4]):r for r in rows(prev/'summary.csv')[1:]}
def save(name,table):
 with (dst/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(table)
changes=[summary[0][:5]+[c+s for c in data[0][-6:] for s in ['前','後']]]
for r in summary[1:]:
 old=before[tuple(r[:4])]
 changes.append(r[:5]+[x for a in zip(old[5:11],r[5:11]) for x in a])
save('changes.csv',changes)
names={r[0]:r[1] for r in data[1:]}
pix=defaultdict(list)
for r in rows('pixels.csv')[1:]:
 if r[-1]:pix[r[0]].append(list(map(float,r[-2:])))
table=[['F','動作','原画との色差前','原画との色差後','増減']]
for i,k in names.items():
 if i in pix:
    a,b=np.mean(pix[i],0)
    table.append([i,k,round(a,4),round(b,4),round(b-a,4)])
 else:table.append([i,k,'','',''])
save('frames.csv',table)
for k in dict.fromkeys(names.values()):
 a=np.array([r[2:4] for r in table[1:] if r[1]==k and r[2]!=''])
 print(k,len(a),a.mean(0),int((a[:,1]<a[:,0]).sum()))
assert len(table)==568 and len(data)==5803
print('frames',len(set(r[0] for r in data[1:])))
print('missing',[(r[0],r[4],r[6]) for r in data[1:] if r[7]=='手' and not r[-1] and r[8]=='全身'][:18])
