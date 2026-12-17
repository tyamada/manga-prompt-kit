from pathlib import Path
import struct,json
import sys
src,dst=map(Path,sys.argv[sys.argv.index('--')+1:])
assert not dst.exists() and src.suffix.lower()=='.vrm'
raw=src.read_bytes()
assert raw[:4]==b'glTF' and len(raw)==int.from_bytes(raw[8:12],'little')
end=20+int.from_bytes(raw[12:16],'little')
doc=json.loads(raw[20:end])
bin=bytearray(raw[end+8:])
sp=doc['extensions']['VRMC_springBone']

import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix,Quaternion
def acc(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
 return np.ndarray((a['count'],{'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]),dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],buffer=bin,offset=v['byteOffset']+a.get('byteOffset',0))
def sm(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def matrix(i):
 n=doc['nodes'][i];x,y,z,w=n.get('rotation',[0,0,0,1])
 m=Matrix.Translation(n.get('translation',[0]*3))@Quaternion((w,x,y,z)).to_matrix().to_4x4()
 return next((matrix(j)@m for j,t in enumerate(doc['nodes']) if i in t.get('children',[])),m)
def coll(i,x,y,z,r):
 p=matrix(i).inverted()@Vector((x,y,z))
 sp['colliders'].append(dict(node=i,shape={'sphere':dict(offset=list(p),radius=r)}))
 return len(sp['colliders'])-1
assert len(sp['springs'])==26 and len(sp['colliders'])==28
assert [s['joints'][0]['node'] for s in sp['springs'][18:]]==[33,30,25,36,41,46,51,55]
assert [doc['nodes'][k]['name'] for k in (1,4,10)]==['J_Bip_C_Hips','J_Bip_C_UpperChest','J_Bip_C_Head']
assert doc['meshes'][2]['primitives'][0]['attributes']['POSITION']==138
assert doc['meshes'][1]['primitives'][1]['attributes']['POSITION']==127
p=acc(138);j=acc(142);w=acc(141)
assert doc['skins'][2]['joints']==list(range(131))
print(matrix(4).translation, matrix(51).translation)
# Classify the exported strands by welded-tip location before editing.
par=list(range(len(p)))
def find(i):
 while i!=par[i]:
  par[i]=par[par[i]];i=par[i]
 return i
for a,b,c in acc(143).reshape(-1,3).tolist():
 par[find(b)]=find(a);par[find(c)]=find(a)
seen={}
for i,v in enumerate(p.round(6)):
 par[find(i)]=find(seen.setdefault(tuple(v),i))
groups={}
for i in range(len(p)):groups.setdefault(find(i),[]).append(i)
body=acc(127)
tops=BVHTree.FromPolygons(body.tolist(),[v for i in [1,5] for v in acc(doc['meshes'][1]['primitives'][i]['indices']).reshape(-1,3).tolist()],all_triangles=True)
tot=[0,0]
for ids in groups.values():
 x,y,z=p[ids][p[ids,1].argmin()]
 if y>1.4:continue
 front=z>0
 tot[int(front)]+=len(ids)
 for i in ids:
  x,y,z=map(float,p[i])
  joint=int(j[i,w[i].argmax()])
  if front:
   a=sm((1.515-y)/.15)
   if y<1.405:
    hit=tops.ray_cast((x,y,.5),(0,0,-1))[0]
    if hit is not None:
     dist=z-hit.z
     gap=.00695+.0018*np.tanh((dist-.012)/.013)
     p[i,2]+=sm((1.397-y)/.075)*(gap-dist)
   weights=[(10,1-a),(4,.965*a),(joint,.035*a)]
  else:
   a=sm((1.535-y)/.275)
   bottom=sm((1.32-y)/.32)
   weights=[(10,1-a),(4,.83*a*(1-bottom)),(1,.83*a*bottom),(joint,.17*a)]
  mix={}
  for k,v in weights:mix[k]=mix.get(k,0)+v
  slots=sorted(((v,k) for k,v in mix.items() if v>0),reverse=True)
  w[i]=0;j[i]=0
  for t,(v,k) in enumerate(slots):
   j[i,t]=k;w[i,t]=v
print(tot)
assert tot==[17743,14088]
for key,fn in [('min',np.min),('max',np.max)]:doc['accessors'][138][key]=fn(p,axis=0).tolist()
for front in [True,False]:
 ids=([coll(4,sign*.064,1.24,.043,.069) for sign in [-1,1]]+[coll(4,0,1.333,.074,.061)]) if front else [coll(4,0,1.235,-.052,.101),coll(1,0,1.035,-.064,.105)]
 sp['colliderGroups'].append(dict(name='Nagi Chest Ribbon' if front else 'Nagi Back Waist',colliders=ids))
 for s in sp['springs'][24:] if front else sp['springs'][18:24]:
  s['colliderGroups'].append(len(sp['colliderGroups'])-1)
  for k in s['joints']:k['dragForce']=.62 if front else .52
js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
dst.write_bytes(raw[:8]+struct.pack('<II4s',28+len(js)+len(bin),len(js),b'JSON')+js+raw[end:end+8]+bin)
