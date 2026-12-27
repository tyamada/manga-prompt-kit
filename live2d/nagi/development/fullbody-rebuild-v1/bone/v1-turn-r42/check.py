import csv
from statistics import mean
def rows(name):
 return list(csv.DictReader(open(name+'.csv', encoding='utf-8-sig')))
def avg(v):return round(mean(v),4)
for name in ['height','natural','matched','inside','locks','between','validation','seam-check','changes']:
 if not __import__("os").path.exists(name+".csv"):continue
 q=rows(name)
 if not q:continue
 print(name,len(q))
 for k in 'newClear filledClear newEnclosed formerEnclosed clusters lostClusters diagonalOnlyLost allPixelsChanged maxPx rigDifferences visibleFlips idlePixelDiff silhouetteChanges earChanges lowerChanges changedFrames'.split():
  if k in q[0]:
   a=[float(r[k]) for r in q if float(r[k])>=0]
   if a:print(k,len(a),sum(a),max(a))
t=rows('timeline');p=rows('parting');f=rows('forehead');h=rows('height')
assert len(p)==len(f)==291 and len(t)==len(h)==97
assert all(r['y41']==r['y42'] for r in h)
for sub in [range(97),[i for i,r in enumerate(t) if r['offset']=='0']]:
 print(len(sub))
 for k in ['hair','edge','slots','skin','step','crownRGB','rootRGB']:
  a=h if k.endswith('RGB') else t
  print(k,*[avg(float(a[i][k+j]) for i in sub) for j in ('41','42')])
 for k,a in [('crownX',p),('x',f),('y',f)]:
  print(k,*[avg(abs(float(a[i*3][k])-float(a[i*3+j][k])) for i in sub) for j in (1,2)])
for i in [14,15,21,22,23,33,34,35,64,72]:
 print(i,*[t[i][k] for k in ('step41','step42')],*[str(p[3*i+j]['crownX'])+'/'+f[3*i+j]['x']+'/'+f[3*i+j]['isolatedPixels'] for j in range(3)])
