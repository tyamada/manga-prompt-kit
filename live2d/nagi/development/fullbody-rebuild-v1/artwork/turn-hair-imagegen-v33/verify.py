from pathlib import Path
from hashlib import sha256
import csv
def read(f):
 return list(csv.DictReader(open(f+'.csv')))
def sha(p):return sha256(p.read_bytes()).digest()
old=Path('../turn-hair-imagegen-v32')
aa=read('actual')
rr=read('roots')
assert len(rr)==66 and len(aa)==33
for i in range(33):
 name=f'f{i*3:03}.png'
 for p in ['full','bare','bangs','short','long','back','composite','layers/bangs','layers/short','layers/long','layers/back']:
  assert (Path(p)/name).exists()
 assert sha(Path('full')/name)==sha(old/'full'/name)
 assert aa[i]['referenceGapCovered']=='0' and aa[i]['stackMismatch']=='0'
print('33 full files unchanged, all outputs present, no bright gap violations or stack errors')
for k in ['v32_gap','v33_gap','v32_emptyRows','v33_emptyRows']:
 print(k,sum(int(x[k])>0 for x in rr),max(int(x[k]) for x in rr))
with open('timeline.csv','w',newline='') as o:
 w=csv.writer(o)
 fields=['hairDiffPct','extraSkin','coveredSkin','changePct','shortChange','longChange','backChange','bangsChange']
 w.writerow(['seconds']+[v+'_'+k for k in fields for v in ['v32','v33']])
 for i,r in enumerate(aa):
  l=[r['time']]
  for k in fields:
   for root,v in [(old,'v32'),(Path('.'),'v33')]:
    d=read(str(root/('actual' if k in r else 'audit-'+v+'/overlap')))[i]
    l.append(d[k])
  w.writerow(l)
