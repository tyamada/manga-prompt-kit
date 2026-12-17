import bpy,sys,numpy as np
from pathlib import Path
from collections import defaultdict
tmp=Path(sys.argv[-1])
s=bpy.context.scene
f=bpy.data.objects['Face']
assert s.frame_end==97 and 'matched' in f.data.shape_keys.animation_data.action.name
tri=[list(p.vertices) for p in f.data.polygons if p.material_index==3]
adj=defaultdict(set)
for t in tri:
 for j in t:adj[j].update(t)
ids={3213}
while True:
 new=set.union(ids,*[adj[i] for i in ids])
 if new==ids:break
 ids=new
print('skin',len(ids),len(adj),2044 in ids,flush=True)
co=np.array([v.co[:] for v in f.data.vertices])
print(co[sorted(ids)].min(0),co[sorted(ids)].max(0))
print([(i,co[i].round(5).tolist()) for i in sorted(ids) if abs(co[i,0])<.0002 and co[i,1]<-.065 and 1.458<co[i,2]<1.48])
out=[]
for i in range(97):
 s.frame_set(i+1)
 e=f.evaluated_get(bpy.context.evaluated_depsgraph_get())
 v=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',v.ravel())
 out.append(v@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3])
np.savez(tmp/'screen.npz',v=out,tri=np.array([t for t in tri if t[0] in ids]),iris=list({i for p in f.data.polygons if p.material_index==1 for i in p.vertices}))
