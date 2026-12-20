from pathlib import Path
import csv,numpy as np
d=Path(__file__).resolve().parent
prev=d.parents[3]/'3d-bone-v1/preview/frame-audit/arms'
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(p,rows):
 with (d/p).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
report=[['対象','部位','指標','件数','v1平均','v2平均','v1中央値','v2中央値']]
def add(t,p,key,values):
 x=np.asarray(values,float)
 report.append([t,p,key,len(x),*x.mean(0).round(3),*np.median(x,axis=0).round(3)])
def pairs(file,n):
 a,b=[read(root/(file+'.csv')) for root in (prev,d)]
 assert len(a)==len(b) and all(r[:n]==s[:n] for r,s in zip(a,b))
 return list(zip(a,b))
a=pairs('arms',9)
dep=pairs('depth',11)
for name in ['全身指定']+list(dict.fromkeys(r[1] for r,s in a if r[3]=='指定')):
 for p in ['上腕','前腕','手']:
    subset=[(r,s) for r,s in a if r[7]==p and r[3]=='指定' and r[8]=='全身' and (name=='全身指定' or r[1]==name)]
    for j,k in enumerate(['始点','終点','角度','長さ','幅','輪郭'],23):
        add(name,p,k,[(r[j],s[j]) for r,s in subset if r[j] and s[j]])
for p in ['上腕','前腕']:
 for lo,hi in [(30,65),(65,91),(30,91)]:
    for j,k in [(13,'手前−奥の幅変化'),(16,'片側膨らみ')]:
        t=[(r[j],s[j]) for r,s in dep if r[7]==p and r[3]=='指定' and lo<=abs(float(r[9]))<hi and r[j] and s[j]]
        if t:add(f'{lo}–{hi}°',p,k,t)
for finger in ['親指','人差し指','中指','薬指','小指']:
 t=[(r,s) for r,s in pairs('tips',8) if r[4]==finger]
 add('原画指定点',finger,'位置',[(r[10],s[10]) for r,s in t])
 add('原画指定点',finger,'局所不一致率',[(1-float(r[11]),1-float(s[11])) for r,s in t])
for i,k in [(8,'肌重心移動'),(14,'最大指移動'),(15,'最大指二階差')]:
 add('全567コマ','手',k,[(r[i],s[i]) for r,s in pairs('steps',4)])
write('delta.csv',report)
for r in report[1:]:
 if r[0] in ['全身指定','全567コマ','原画指定点'] or '°' in r[0]:print(*r[:6])
for r,s in dep:
 if r[0] in ['51','54','128','130','141','240'] and r[6]=='左' and r[3]=='指定' and r[11]:
    print(r[0],r[7],r[11],r[12],s[12],r[14],r[15],s[15])
