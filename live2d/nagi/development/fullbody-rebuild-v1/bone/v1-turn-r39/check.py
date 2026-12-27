from pathlib import Path
import csv,statistics,math,json,re
def read(name):
 return list(csv.DictReader(open(name+'.csv',encoding='utf-8-sig')))
def table(name,header,lines):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(lines)
def num(x):return round(x,3)
allrows=[x for x in read('audit') if x['zone']=='all']
assert len(allrows)==194
prior=read('../v1-turn-r38/timeline')
selected=[i for i,r in enumerate(prior) if float(r['slots38'])>float(r['slots37'])]
assert selected==[14,15,16,17,19,20,21,78]
items=[]
for k in ('slotsXor','hairXor','skinXor','edge','clearInside'):
 errors=[]
 for i,r in enumerate(prior):
  x,y=allrows[2*i:2*i+2]
  assert x['rev']=='38' and y['rev']=='39' and x['frame']==y['frame']==str(i)
  if k=='slotsXor':
   assert abs(float(x[k])-float(r['slots38']))<.001
   if i in selected:items.append([i,x['time'],x['art'],x['offset'],r['slots37'],x[k],y[k],num(float(y[k])-float(x[k]))])
  errors.append(num(float(y[k])-float(x[k])))
 print(k,errors.count(0),min(errors),max(errors),[i for i,z in enumerate(errors) if z>0])
table('target','frame seconds art offset r37 r38 r39 delta',items)
for name in ['matched','natural','locks','inside','validation','between','seam-check']:
 if not Path(name+'.csv').exists():continue
 q=read(name)
 print(name,len(q))
 for k in 'newClear filledClear newEnclosed formerEnclosed clusters lostClusters allPixelsChanged maxPx rigDifferences visibleFlips idlePixelDiff'.split():
  if q and k in q[0]:
   a=[float(r[k]) for r in q if float(r[k])>=0]
   if a:print(k,len(a),sum(a),max(a))
if Path('parting.csv').exists() and Path('forehead.csv').exists():
 a=read('parting');b=read('forehead')
 if len(a)==len(b)==291:
  for k in range(3):
   for key,src in [('crownX',a),('x',b),('y',b),('isolatedPixels',b)]:
    vals=[float(r[key]) for r in src[k::3]]
    print(k,key,min(vals),max(vals),max(abs(u-v) for u,v in zip(vals,vals[1:])))
  print('spots',[(i,b[i*3+2]['isolatedPixels']) for i in range(97) if int(b[i*3+2]['isolatedCount'])])
  print('large',[(i,b[i*3]['x'],b[i*3+2]['x']) for i in [0,15,19,23,72,78]])
  for i in [23,72]:
   for r in a[i*3:i*3+3]:print(i,r['source'],r['hairGradient'],r['earGradient'])
