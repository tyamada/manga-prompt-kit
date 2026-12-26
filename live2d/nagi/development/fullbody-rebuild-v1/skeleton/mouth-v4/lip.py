import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
v=read(A/'views.csv');points=read(D/'projection.csv')
measure=[['frame','id','angle','input','estimatedGapPx','redHeightPx','deltaPx']]
for r in v:
 f=int(r['frame']);a=int(r['angle'])
 if r['id'] in ('N0041','N0042','N0182'):continue
 p=next(x for x in points if x['frame']==r['frame'] and x['joint']=='mouth' and x['id']==r['id'] and x['angle']==r['angle'])
 sc=float(r['scale']);x=float(r['cx'])+float(p['readX'])*sc;y=float(r['top'])+float(p['readY'])*sc
 rgb=image(A/r['path'])
 R,G,B=rgb[round(y-15*sc):round(y+15*sc),round(x-14*sc):round(x+14*sc)].transpose(2,0,1)
 mask=(R-G>.135)&(R-B>.085)&(G<.68)&(R>.25)
 line=mask.sum(1)>=max(1,sc*1.2)
 spans=np.diff(np.flatnonzero(np.diff(np.r_[0,line,0])))[::2]
 h=max(spans,default=0)/sc
 measure.append([f,r['id'],a,round(X[f],3),round(12*X[f],2),round(h,2),round(h-12*X[f],2)])
write(D/'opening.csv',measure)
