import csv,json
def read(d,f):return list(csv.DictReader(open(d+f+'.csv',encoding='utf-8-sig')))
for d in ['../mouth-v3/','']:
 t=read(d,'projection');o=read(d,'outline');lip=read(d,'opening')
 for n,a,f in [(57,-45,17),(67,45,3),(68,45,6),(69,45,9),(186,90,28),(186,-90,28),(70,90,11),(71,90,13),(72,90,15)]:
  def match(r):return (r['id'],r['angle'],r['frame'])==(f'N{n:04}',str(a),str(f))
  print(n,a,[r['joint']+' '+r['difference'] for r in t if match(r) and r['difference']],next(r['outsidePx'] for r in o if match(r) and r['joint']=='bow.R'),next(r['redHeightPx'] for r in lip if match(r)))
assert json.load(open('../mouth-v3/motion.json'))['positions']==json.load(open('motion.json'))['positions']
