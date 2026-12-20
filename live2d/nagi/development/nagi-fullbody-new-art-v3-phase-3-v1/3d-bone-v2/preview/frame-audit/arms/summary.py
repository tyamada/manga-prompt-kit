from pathlib import Path
import numpy as np,csv,collections
d=Path(__file__).resolve().parent
def read(p):
 with (d/p).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(p,rows):
 with (d/p).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
a=read('arms.csv')
f=read('digits.csv')
m=read('../' * 3+'../psd-arm-fold/preview/frame-audit/arms/ray-fit/motion.csv')
print(collections.Counter((r[3],r[8]) for r in a[::6]))
def med(rows,cols):
 return [round(float(np.nanmedian([float(r[c]) for r in rows if r[c]])),2) for c in cols]
def top(rows,c,num=5):
 return ' '.join(str(r[0])+'='+str(r[c]) for r in sorted([r for r in rows if r[c]],key=lambda r:-float(r[c]))[:num])
out=[['動作','部位','全身指定F数','比較組数','始点差','終点差','角度差','長さ差','幅差','輪郭差']]
for motion in dict.fromkeys(r[1] for r in a if r[3]=='指定'):
 for part in ['上腕','前腕','手']:
    t=[r for r in a if r[3]=='指定' and r[8]=='全身' and r[1]==motion and r[7]==part and r[23]]
    out.append([motion,part,len(set(r[0] for r in t)),len(t),*med(t,range(23,29))])
    print(*out[-1])
write('summary.csv',out)
steps=read('steps.csv')
assert len(steps)==1134 and len(a)==5802 and len(f)==5670 and all(r[7] for r in f)
print('boundary',max(float(r[14]) for r in steps if int(r[0]) in [15,97,105,190,198,279,287,390,398,495,504,566]))
print('counts',collections.Counter((r[3],r[8]) for r in a[::6]))
print('full',len(set(r[0] for r in a if r[3]=='指定' and r[8]=='全身')))
for r in a:
 if r[0] in ['141','240','263','517'] and r[7]=='手' and r[8]=='全身':print(r[0],r[6],r[9:11],r[16:18],r[23])
