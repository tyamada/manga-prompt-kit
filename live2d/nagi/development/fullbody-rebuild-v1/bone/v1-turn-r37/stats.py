import csv,math
def read(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
for f in ['matched','between','split','anchors','validation']:
 a=read(f)
 print(f,len(a))
 for k in a[0]:
  if k in 'newClear filledClear matchingGaps lostGaps matchingSkin lostSkin noGapWithin1px newHairOnGap visibleFlips upperMaxDeg tipMaxDeg mask_support rigDifferences maxVertexDeltaPx maxAlphaDelta idlePixelDiff'.split():
   x=[float(r[k]) for r in a if float(r[k])>=0]
   print(k,len(x),min(x),max(x),sum(x))
b={}
err=0
for r in read('bones'):
 q=[[float(r[k+i]) for i in 'xyz'] for k in 'rmt']
 v=[math.dist(x,y) for x,y in zip(q,q[1:])]
 a=b.setdefault(r['mesh'],v)
 err=max(err,*[abs(i-j) for i,j in zip(a,v)])
print(err)
