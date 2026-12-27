import csv,json
def data(d,k):return list(csv.DictReader(open(d+k+'.csv',encoding='utf-8-sig')))
for d in ('../mouth-v2/',''):
 def pick(file,i,a,k,key='difference'):return next(r[key] for r in data(d,file) if r['id']==i and r['angle']==str(a) and r.get('joint')==k)
 for a in (45,-45):
  print('ring',a,pick('outline','N0182',a,'ringTip.'+('R' if a>0 else 'L'),'outsidePx'),'lid',pick('projection','N0182',a,'upperLid.R'))
 print('chin',[(p['id1'],p['angle'],p['gapPerFrame']) for p in data(d,'intervals') if p['from']=='36' and p['joint']=='chin' and abs(int(p['angle']))==90])
 print('gap75',pick('opening','N0075',-45,None,'redHeightPx'))
 print('N0186',pick('projection','N0186',45,'mouth'),pick('outline','N0186',-45,'ringTip.L','outsidePx'))
 print('sides',[(p['joint'],p['difference']) for p in data(d,'projection') if p['frame']=='28' and p['angle']=='90' and p['id']=='N0186' and p['difference']])
 print('lips',pick('opening','N0186',90,None,'redHeightPx'),pick('opening','N0186',-90,None,'redHeightPx'))
 print('acceleration',[(r['frame'],r['accelPxPerFrame2']) for r in data(d,'continuity') if r['joint']=='chin' and 36<=int(r['frame'])<=39])
old,new=[json.load(open(d+'motion.json'))['positions'] for d in ('../mouth-v2/','')]
print([(k,f) for k in old for f in range(63) if old[k][f]!=new[k][f]])
