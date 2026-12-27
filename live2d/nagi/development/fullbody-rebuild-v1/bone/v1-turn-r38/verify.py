import csv,math
def rows(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
a=rows('bones');b=rows('../v1-turn-r37/bones')
assert len(a)==len(b)==40*567
assert all(x==y for x,y in zip(a,b) if not x['mesh'].startswith('Hair_ShortRoot'))
print(max(float(r['maxPx']) for r in rows('seam-check')))
for f in ['natural','locks']:
 try:
  q=rows(f)
  print(f,len(q),[(k,sum(int(r[k]) for r in q)) for k in ('clusters','lostClusters','commonPixels','allPixelsChanged')])
 except FileNotFoundError:pass
q=rows('audit')
for name in ['all','short']:
 x=[r for r in q if r['zone']==name]
 for k in ['hairXor','skinXor','slotsXor','edge']:
  if k=='edge' and name!='all':continue
  v=[float(t[k])-float(s[k]) for s,t in zip(x[::2],x[1::2])]
  print(name,k,sum(t<0 for t in v),sum(t>0 for t in v),max(v),v.index(max(v)))
