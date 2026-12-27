from pathlib import Path
import csv
from hashlib import sha256
def read(path):
 return list(csv.DictReader(open(path)))
def digest(p):return sha256(p.read_bytes()).digest()
prev=Path('../turn-hair-imagegen-v17')
with open('preserved.csv','w',newline='') as out:
 w=csv.writer(out)
 keys=['full','bare','bangs','short','long','back','composite','layers/back','layers/bangs','layers/short','layers/long']
 w.writerow(['time']+keys)
 for i in range(33):
  name=f'f{i*3:03}.png'
  same=[int(digest(prev/k/name)==digest(Path(k)/name)) for k in keys]
  assert same[0] and (i in (0,25,26,30,31,32) or all(same)) and all(same[8:10]) and (i in (0,25,26,30,31,32) or same[10])
  w.writerow([f'{i*.1:.2f}']+same)
  if not all(same):print(i,same)
for a in read('roots.csv'):
 assert int(a['v18_gap'])==int(a['v18_emptyRows'])==0
for a in read('curves.csv'):
 assert int(a['v18large'])==0
for a in read('timeline.csv')[0:31]:
 print(a['seconds'],*[a['v17_'+k]+' → '+a['v18_'+k] for k in ['hairDiffPct','extraSkin','coveredSkin','backChange','changePct']])
