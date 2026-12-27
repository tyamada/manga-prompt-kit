from pathlib import Path
import csv
from hashlib import sha256
def read(path):
 return list(csv.DictReader(open(path)))
def digest(p):return sha256(p.read_bytes()).digest()
prev=Path('../turn-hair-imagegen-v20')
with open('preserved.csv','w',newline='') as out:
 w=csv.writer(out)
 keys=['full','bare','bangs','short','long','back','composite','layers/back','layers/bangs','layers/short','layers/long']
 w.writerow(['time']+keys)
 for i in range(33):
  name=f'f{i*3:03}.png'
  same=[int(digest(prev/k/name)==digest(Path(k)/name)) for k in keys]
  assert same[0] and (i in (6,20,21,26,27,28) or all(same)) and all(same[8:10]) and (i in (6,20,21,26,27,28) or same[10])
  w.writerow([f'{i*.1:.2f}']+same)
  if not all(same):print(i,same)
for a in read('roots.csv'):
 assert int(a['v21_gap'])==int(a['v21_emptyRows'])==0
for a in read('curves.csv'):
 assert int(a['v21large'])==0
for a in read('timeline.csv')[0:31]:
 print(a['seconds'],*[a['v20_'+k]+' → '+a['v21_'+k] for k in ['hairDiffPct','extraSkin','coveredSkin','backChange','changePct']])
