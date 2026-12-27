from pathlib import Path
import csv
from hashlib import sha256
def read(path):
 return list(csv.DictReader(open(path)))
def digest(p):return sha256(p.read_bytes()).digest()
prev=Path('../turn-hair-imagegen-v45')
with open('preserved.csv','w',newline='') as out:
 w=csv.writer(out)
 keys=['full','bare','bangs','short','long','back','composite','layers/back','layers/bangs','layers/short','layers/long']
 w.writerow(['time']+keys)
 for i in range(33):
  name=f'f{i*3:03}.png'
  same=[int(digest(prev/k/name)==digest(Path(k)/name)) for k in keys]
  assert same[0] and (i in (1,13,14,30) or all(same)) and same[10] and (i in (13,14) or (same[7] and same[9])) and (i==30 or same[8])
  w.writerow([f'{i*.1:.2f}']+same)
  if not all(same):print(i,same)
for a in read('roots.csv'):
 assert int(a['v46_gap'])==int(a['v46_emptyRows'])==0
for a in read('curves.csv'):
 assert int(a['v46large'])==0
for a in read('timeline.csv')[0:31]:
 print(a['seconds'],*[a['v45_'+k]+' → '+a['v46_'+k] for k in ['hairDiffPct','extraSkin','coveredSkin','backChange','changePct']])
