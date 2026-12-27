import csv
from statistics import mean
def rows(n):
 with open(n+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def avg(v):return round(mean(v),4)
for side in 'LR':
 for exact in [False,True]:
  q=[r for r in rows('short-contour') if r['screenSide']==side and r['rev']=='41' and (not exact or r['offset']=='0')]
  print(side,len(q),sum(int(r['changedFrom40']) for r in q))
  for k in ['edgeDistance','maskXor','rootXor','earXor','endXor']:
   print(k,avg(float(r[k]) for r in q),max((float(r[k]),r['frame']) for r in q))
  a=[r for r in rows('sections') if r['part']=='short'+side and (not exact or r['offset']=='0')]
  for k in ['edge','width']:
   v=[abs(float(r['art_'+k])-float(r['r41_'+k])) for r in a if r['art_'+k] and r['r41_'+k]]
   print(k,len(v),avg(v))
