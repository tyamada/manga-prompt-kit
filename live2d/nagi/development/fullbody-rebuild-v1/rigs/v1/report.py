from build import *
for mode in ['Phase3','Bone']:
 folder=D/mode
 pts=[{} for _ in frames]
 for line in (tmp/(mode+'.native')).read_text().splitlines():
  t,k,x,y=line.split(',')
  pts[int(t)][k]=complex(float(x),float(y))
 rows=[['total','motion','frame','worst','errorPx','maxFootPx','maxStepErrorPx','armProjectionErrorPx']]
 prev={}
 for i,frame in enumerate(F):
  assert len(pts[i])==len(N)
  diff={k:pts[i][clean(k)]-z for k,z in frame.items()}
  assert all(math.isfinite(abs(z)) for z in diff.values())
  arm=max(abs(abs(pts[i][a+s]-pts[i][b+s])-abs(frame[a+'.'+s]-frame[b+'.'+s])) for s in 'RL' for a,b in [('shoulder','elbow'),('elbow','wrist')])
  k=max(diff,key=lambda k:abs(diff[k]))
  feet=max(abs(diff[k]) for k in N if 'Floor' in k)
  step=max(abs(z-prev.get(k,z)) for k,z in diff.items())
  rows.append([i,*source[i],k,abs(diff[k]),feet,step,arm])
  prev=diff
 print(mode,max(rows[1:],key=lambda r:r[4]),*[max(q[i] for q in rows[1:]) for i in range(4,8)])
 table(folder/'cubism.csv',rows)
 assert max(max(r[4:]) for r in rows[1:])<.1
 a=list(csv.DictReader((folder/'tree.csv').open(encoding='utf-8-sig')))
 def branch(p,level):
  for r in a:
   if r['parent']==p:
    yield '  '*level+r['type']+' '+r['id']+('   '+r['input'] if r['input']!='-' else '')
    yield from branch(r['id'],level+1)
 lines=list(branch('-',0));assert len(lines)==len(a)
 (folder/'hierarchy.md').write_text('# '+('3Dボーン版' if mode=='Bone' else 'フェーズ3版')+' v1　親子図\n\nR は回転、W はワープ。字下げは親子関係、右欄は入力を示す。\n\n```text\n'+'\n'.join(lines)+'\n```\n',encoding='utf8')
