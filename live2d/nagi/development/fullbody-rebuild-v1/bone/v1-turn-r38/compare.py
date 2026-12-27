import csv,math,statistics,json,re
from pathlib import Path
def rows(name):return list(csv.DictReader(open(name+'.csv',encoding='utf-8-sig')))
def mean(a):return round(statistics.mean(a),4)
a=rows('audit')
allrows=[r for r in a if r['zone']=='all']
assert len(a)==970 and len(allrows)==194
for i,(x,y) in enumerate(zip(allrows[::2],allrows[1::2])):
 assert int(x['frame'])==int(y['frame'])==i
 assert x['rev']=='37' and y['rev']=='38'
 if i not in range(14,31) and i not in range(66,79):
  assert x['mae']==y['mae'] and x['hairXor']==y['hairXor'] and x['slotsXor']==y['slotsXor']
for i in (18,23,72):
 for r in allrows[2*i:2*i+2]:
  print(i,r['rev'],*[r[k] for k in ('hairXor','skinXor','slotsXor','edge')])
for name in ['all','short','bangs']:
 for v in ['37','38']:
  xx=[r for r in a if r['zone']==name and r['rev']==v]
  print(name,v,*[mean(float(k[z]) for k in xx) for z in ('hairXor','slotsXor','skinXor','mae')])
if Path('regions.csv').exists():
 for r in rows('regions'):
  if r['frame']==r['mesh'].split('_')[1]:
   print(r['mesh'],r['art'],r['rev'],*[round(float(r[k]),2) for k in ('hairXor','skinXor','slotsXor','rgb')])
if Path('matched.csv').exists():
 for name in ('matched','inside','natural','locks'):
  if not Path(name+'.csv').exists():continue
  q=rows(name)
  if q:print(name,[(k,sum(int(r[k]) for r in q)) for k in q[0] if k not in ('frame','offset','zone','lowestAlphaDelta')])
