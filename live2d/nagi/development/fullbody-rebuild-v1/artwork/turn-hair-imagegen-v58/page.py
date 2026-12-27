from pathlib import Path
import csv,json,statistics
def read(p):
 return list(csv.DictReader(open(p+'.csv')))
frames=read('times')
features=read('audit-v58/features')
edges=read('audit-v58/edges')
over=read('audit-v58/overlap')
before=read('../turn-hair-imagegen-v57/audit-v57/overlap')
actual=read('actual')
assert len(features)==231 and len(over)==len(frames)==len(actual)==33
for i,row in enumerate(frames):
 row['f']=features[i*7:i*7+7]
 row['e']={d['test']:list(d.values())[2:] for d in edges if d['time']==row['seconds']}
 row['o']=over[i]
 row['v']=before[i]
 row['a']=actual[i]
 row['old']=read('../turn-hair-imagegen-v57/actual')[i]
 file=Path(row['sheet']).name
 for path in ['bare','full','bangs','short','long','back','composite','layers/bangs','layers/short','layers/long','layers/back','audit-v58/check']:
  assert Path(path,file).exists()
 assert actual[i]['stackMismatch']=='0'
for key in ['hairDiffPct','extraSkin','coveredSkin','changePct','referenceGapCovered','meanAbsRGB']:
 a=[(float(r[key]),r['time']) for r in actual if r[key]]
 print(key,round(statistics.mean(x for x,t in a),2),max(a))
for key in list(over[0])[1:]:
 a=[(float(r[key]),r['time']) for r in over if r[key]]
 print(key,round(statistics.mean(x for x,t in a),2),max(a))
assert all(Path('full',p.name).exists() for p in Path('bare').glob('*.png'))
Path('index.html').write_text(Path('template.html').read_text(encoding='utf8').replace('DATASET',json.dumps(frames)),encoding='utf8')
