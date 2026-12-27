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
 w.writerow(['seconds','v59_eye_spread','v60_eye_spread','v59_bow_spread','v60_bow_spread','v59_jaw','v60_jaw','v59_brow','v60_brow','v59_eye','v60_eye','v59_nose','v60_nose','v59_mouth','v60_mouth','v59_ear','v60_ear','v59_neck','v60_neck','v59_collar','v60_collar'])
 paths=['../turn-hair-imagegen-v59/audit-v59/','audit-v60/']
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
