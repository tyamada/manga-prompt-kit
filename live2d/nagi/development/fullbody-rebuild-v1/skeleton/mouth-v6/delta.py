import csv,json,statistics
from pathlib import Path
def read(d,f):return list(csv.DictReader((Path(d)/(f+'.csv')).open(encoding='utf-8-sig')))
for d in ['../mouth-v5/','']:
 t=read(d,'projection');o=read(d,'outline');lip=read(d,'opening')
 for n,a in [(57,45),(186,-45),(78,-90)]+[(i,-90) for i in range(70,73)]:
  def match(r):return (r['id'],r['angle'])==(f'N{n:04}',str(a))
  print(n,a,[r['joint']+' '+r['difference'] for r in t if match(r) and r['difference']],next(r['outsidePx'] for r in o if match(r) and r['joint']==('ringTip.L' if n==186 else 'bow.R')),next((r['redHeightPx'] for r in lip if match(r)),None))
 for frames,a,k in [([17,43],45,'eye.L'),([28,36],-45,'eye.R'),([51],-90,'eye.L'),([51],-90,'chin'),([11,13,15],-90,'mouth')]:
  v=[float(r['gapPerFrame']) for r in read(d,'intervals') if r['joint']==k and int(r['angle'])==a and (int(r['from']) in frames or int(r['to']) in frames)]
  print(a,k,frames,len(v),round(statistics.mean(v),3),max(v))
assert json.load(open('../mouth-v5/motion.json'))['positions']==json.load(open('motion.json'))['positions']
