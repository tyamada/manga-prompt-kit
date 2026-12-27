from pathlib import Path
from hashlib import sha256
import csv,statistics as st
def rows(file):return list(csv.DictReader(open(file+'.csv')))
def digest(file):return sha256(file.read_bytes()).digest()
names='full bare bangs short long back'.split()
for name in names+['composite']:
 p=Path(name)
 assert len(list(p.glob('*.png')))==33
 assert digest(p/'f000.png')==digest(p/'f096.png')
print('Loop exact')
with open('compare.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['seconds','v20_eye_spread','v21_eye_spread','v20_bow_spread','v21_bow_spread','v20_jaw','v21_jaw','v20_brow','v21_brow','v20_eye','v21_eye','v20_nose','v21_nose','v20_mouth','v21_mouth','v20_ear','v21_ear','v20_neck','v21_neck','v20_collar','v21_collar'])
 paths=['../turn-hair-imagegen-v20/audit-v20/','audit-v21/']
 for i in range(33):
  d=[f'{i/10:.2f}']
  for k in ['eyeMid','bowY']:
   for p in paths:
    vals=[float(x[k]) for x in rows(p+'features')[i*7+1:i*7+7]]
    d.append(round(max(vals)-min(vals),2))
  for part in ['jaw','brow','eye','nose','mouth','ear','neck','collar']:
   for p in paths:
    vals=[float(v) for x in rows(p+'edges') if x['time']==d[0] and x['test'] in names[1:] for k,v in x.items() if k.startswith(part) and v]
    d.append(round(st.mean(vals),2) if vals else '')
  w.writerow(d)
r=rows('compare')
for k in list(r[0])[1:]:
 a=[(float(x[k]),x['seconds']) for x in r if x[k]]
 print(k,round(st.mean(x for x,t in a),2),max(a))
