from pathlib import Path
import csv,json
def read(p):
 return list(csv.DictReader(open(p+'.csv')))
frames=read('../times')
features=read('features')
edges=read('edges')
over=read('overlap')
assert len(features)==231 and len(over)==len(frames)==33
for i,row in enumerate(frames):
 row['f']=features[i*7:i*7+7]
 row['e']={d['test']:list(d.values())[2:] for d in edges if d['time']==row['seconds']}
 row['o']=over[i]
 assert len(row['f'])==7 and Path('check',Path(row['sheet']).name).exists()
 for d in row['f']:
  assert Path('../../turn-hair-v1/full' if d['part']=='guide' else '../'+d['part'],Path(row['sheet']).name).exists()
 for k in ('source_left','source_right'):
  assert Path('../../../bone/v1-turn-r13/hair-art/'+row[k]+'-plain.png').exists()
Path('index.html').write_text(Path('template.html').read_text(encoding='utf8').replace('DATASET',json.dumps(frames)),encoding='utf8')
