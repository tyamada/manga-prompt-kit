import csv,json,os
from pathlib import Path
r=list(csv.DictReader(open('times.csv')))
a=list(csv.DictReader(open('../../bone/v1-turn-r42/frames.csv')))
assert len(r)==33
for d in r:
 d['left']=a[int(d['previous'])]['id']
 d['right']=a[int(d['next'])]['id']
template=Path('template.html').read_text()
Path('index.html').write_bytes(template.replace('DATA',json.dumps(r,ensure_ascii=False)).encode())
