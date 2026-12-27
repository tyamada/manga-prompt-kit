from pathlib import Path
import csv
from hashlib import sha256
def read(path):
 return list(csv.DictReader(open(path)))
def digest(p):return sha256(p.read_bytes()).digest()
prev=Path('../turn-hair-imagegen-v48')
with open('preserved.csv','w',newline='') as out:
 w=csv.writer(out)
 keys=['full','bare','bangs','short','long','back','composite','layers/back','layers/bangs','layers/short','layers/long']
 w.writerow(['time']+keys)
 for i in range(33):
  name=f'f{i*3:03}.png'
  same=[int(digest(prev/k/name)==digest(Path(k)/name)) for k in keys]
  assert same[0] and (i in (3,5,11,17,19,24) or all(same)) and same[8] and (i in (5,24) or all(same[7:]))
  w.writerow([f'{i*.1:.2f}']+same)
  if not all(same):print(i,same)
for a in read('roots.csv'):
 assert int(a['v49_gap'])==int(a['v49_emptyRows'])==0
for a in read('curves.csv'):
 assert int(a['v49large'])==0
for a in read('timeline.csv')[0:31]:
 print(a['seconds'],*[a['v48_'+k]+' → '+a['v49_'+k] for k in ['hairDiffPct','extraSkin','coveredSkin','backChange','changePct']])
