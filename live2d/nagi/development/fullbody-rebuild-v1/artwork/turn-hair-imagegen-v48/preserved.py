from pathlib import Path
import csv
from hashlib import sha256
def read(path):
 return list(csv.DictReader(open(path)))
def digest(p):return sha256(p.read_bytes()).digest()
prev=Path('../turn-hair-imagegen-v47')
with open('preserved.csv','w',newline='') as out:
 w=csv.writer(out)
 keys=['full','bare','bangs','short','long','back','composite','layers/back','layers/bangs','layers/short','layers/long']
 w.writerow(['time']+keys)
 for i in range(33):
  name=f'f{i*3:03}.png'
  same=[int(digest(prev/k/name)==digest(Path(k)/name)) for k in keys]
  assert same[0] and (i in (2,4,8,9,10,16,20) or all(same)) and (i in (4,9,10,20) or all(same[7:10]) and (i==16 or same[10]))
  w.writerow([f'{i*.1:.2f}']+same)
  if not all(same):print(i,same)
for a in read('roots.csv'):
 assert int(a['v48_gap'])==int(a['v48_emptyRows'])==0
for a in read('curves.csv'):
 assert int(a['v48large'])==0
for a in read('timeline.csv')[0:31]:
 print(a['seconds'],*[a['v47_'+k]+' → '+a['v48_'+k] for k in ['hairDiffPct','extraSkin','coveredSkin','backChange','changePct']])
