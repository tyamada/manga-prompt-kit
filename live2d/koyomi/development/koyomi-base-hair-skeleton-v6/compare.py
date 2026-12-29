"""Read only aggregate errors from v5 for an independent acceptance check."""
import csv,json
from pathlib import Path
import numpy as np
old=Path('../koyomi-base-hair-skeleton-v5')
def scores(folder):
    rows=list(csv.DictReader((folder/'positions.csv').open()))
    return {(int(r['angle']),r['id'],int(r['node'])):float(r['error_px']) for r in rows}
before=scores(old);after=scores(Path('.'))
assert before.keys()==after.keys() and len(after)==1179
def means(condition):
    items=[k for k in after if condition(*k)]
    return [len(items),*[round(float(np.mean([data[k] for k in items])),5) for data in [before,after]]]
with open('compare.csv','w') as stream:
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(['group','n','v5_px','v6_px'])
    for a in range(0,360,45):
        row=means(lambda angle,k,i:angle==a)
        assert row[-1]<row[-2]
        out.writerow([a,*row])
    out.writerow(['B1 root',*means(lambda a,k,i:k=='B1' and i==0)])
    out.writerow(['B1 270',*means(lambda a,k,i:k=='B1' and a==270)])
    out.writerow(['B6 315',*means(lambda a,k,i:k=='B6' and a==315)])
    out.writerow(['all',*means(lambda *x:True)])
for key in [(270,'B1',0),(315,'B6',7)]:assert after[key]<.001
oldStats=json.loads((old/'report.json').read_text())
newStats=json.loads(Path('report.json').read_text())
with open('motion.csv','w') as stream:
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(['test','metric','v5','v6'])
    for k in newStats:
        if k=='fit':continue
        for name in ['maxLengthRatio','maxMove','maxSecond']:
            a=oldStats[k][name];b=newStats[k][name]
            out.writerow([k,name,round(a,7),round(b,7)])
            assert b<a,(k,name,a,b)
print('OK',sum(after[k]>before[k]+.001 for k in before),'increased')
