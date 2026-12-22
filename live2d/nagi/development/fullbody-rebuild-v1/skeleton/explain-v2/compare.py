from pathlib import Path
import csv,statistics as st,hashlib
D=Path(__file__).resolve().parent
old=D/'../explain-v1'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
assert (old/'observed.csv').read_bytes()==(D/'observed.csv').read_bytes()
for v in rows(D/'../../artwork/explain-v3/views.csv'):
 assert hashlib.sha256((D/'../../artwork/explain-v3'/v['path']).read_bytes()).hexdigest()==v['hash']
def save(name,lines):
 with (D/name).open('w',encoding='utf-8-sig',newline='') as file:csv.writer(file,lineterminator='\n').writerows(lines)
a,b=[rows(p/'projection.csv') for p in (old,D)]
assert len(a)==len(b)==18700
groups={}
for r,s in zip(a,b):
 assert all(r[k]==s[k] for k in ('frame','id','angle','joint','observedX','observedY','tolerance'))
 if not r['over']:continue
 for key in ('all',r['joint'],'angle'+r['angle'],'frame'+r['frame']+'-'+r['id']):
  groups.setdefault(key,[]).append((float(r['displayError']),float(s['displayError']),int(r['over']),int(s['over'])))
 if r['angle']=='-45' and int(r['frame'])%2==1 and r['frame']!='25':
  groups.setdefault('unusedOddLeft45',[]).append((float(r['displayError']),float(s['displayError']),int(r['over']),int(s['over'])))
lines=[['group','count','meanV1','meanV2','medianV1','medianV2','maxV1','maxV2','overV1','overV2']]
for name,pairs in groups.items():
 v=list(zip(*pairs))
 lines.append([name,len(pairs),*[round(fn(z),5) for fn in (st.mean,st.median,max) for z in v[:2]],sum(v[2]),sum(v[3])])
save('comparison.csv',lines)
lines=[['from','to','joint','measurement','v1Max','v1Frame','v2Max','v2Frame']]
runs=[rows(p/'continuity.csv') for p in (old,D)]
for start,end in [(0,84),(17,22),(23,27),(32,37)]:
 for name in sorted(set(r['joint'] for r in runs[0])):
  vals=[[r for r in run if r['joint']==name and start<=int(r['frame'])<=end] for run in runs]
  for k in list(vals[0][0])[-4:]:
   win=[max(z,key=lambda r:float(r[k])) for z in vals]
   lines.append([start,end,name,k,*[x for r in win for x in (r[k],r['frame'])]])
save('peaks.csv',lines)
assert len(runs[1])==9265
assert max(abs(float(r['lengthDeltaCm'])) for r in runs[1])<.0001
assert max(float(r['lockErrorPx']) for r in rows(D/'summary.csv'))<.001
for r in rows(D/'frames.csv'):
 assert (D/'preview'/('F%03d-%s.jpg'%(int(r['frame']),r['id']))).is_file()
 if r['frame'] in ['0','25','84']:assert r['over']=='0'
print('checked')
