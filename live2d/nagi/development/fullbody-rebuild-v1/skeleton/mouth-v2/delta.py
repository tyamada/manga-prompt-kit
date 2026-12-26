import csv,statistics,json
for d in ['../mouth-v1/','']:
 def read(n):return list(csv.DictReader(open(d+n+'.csv',encoding='utf-8-sig')))
 q=read('projection')
 for id,a,k in [('N0186',45,'mouth'),('N0054',-45,'eye.R'),('N0058',-45,'eye.R')]:
  print(id,k,next(r['difference'] for r in q if r['angle']==str(a) and r['id']==id and r['joint']==k))
 print('ring',next(r['outsidePx'] for r in read('outline') if r['angle']=='-45' and r['id']=='N0186' and r['joint']=='ringTip.L'))
 print('chin',[(r['angle'],r['gapPerFrame']) for r in read('intervals') if r['from']=='51' and r['joint']=='chin'])
 errors=[]
 for n in [73,74,75,58,186,76,77]:
  h=[float(r['redHeightPx']) for r in read('opening') if r['id']==f'N{n:04}'][:5]
  print(n,h)
  errors.extend(abs(h[i]-h[2]) for i in (0,1,3,4))
 print('gap',statistics.mean(errors))
 p=json.load(open(d+'motion.json'))['positions']
 print('holds',all(v[f]==v[a] for v in p.values() for a,b in [(28,36),(53,62)] for f in range(a,b+1)),(p['chin'][0][1]-p['chin'][28][1])*930/169)
