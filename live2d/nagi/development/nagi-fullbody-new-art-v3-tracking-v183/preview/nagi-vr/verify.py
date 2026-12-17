import bpy,json,sys,csv,numpy as np,math
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[5]/'vrmodel/nagi'))
from verify_hair_clearance import evaluated_surfaces
tmp=Path(sys.argv[-1]).resolve()
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
face=bpy.data.objects['Face']
keys=face.data.shape_keys
motion=json.loads((tmp/'motion.json').read_text())
assert scene.frame_end==97 and scene.render.fps==30
scale=motion['scale']
ids=list({i for p in face.data.polygons if p.material_index==1 for i in p.vertices})
eyes=[[i for i in ids if sign*face.data.vertices[i].co.x>0] for sign in (-1,1)]
def evaluated(o):
 f=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 a=np.empty((len(f.data.vertices),3),'f')
 f.data.vertices.foreach_get('co',a.ravel())
 return a@np.array(f.matrix_world)[:3,:3].T+np.array(f.matrix_world)[:3,3]
records=[]
for mode in ['matched','continuity','turn']:
 for obj,kind in [(rig,'Rig'),(keys,'Face')]:
  obj.animation_data.action=bpy.data.actions['Nagi183-'+mode+'-'+kind]
 for i in range(97):
  scene.frame_set(i+1)
  co=evaluated(face)
  assert len(co)==4231
  p=np.vstack([*[.5*(co[e].min(0)+co[e].max(0)) for e in eyes],co[3213],co[2044]])[:,[0,2]]
  if not i:
   origin=p[:2].mean(0)
   front=p[2].copy()
  projected=(p-origin)*[scale,-scale]+[324,277]
  shut=keys.key_blocks[14].value
  assert abs(shut-(motion['blink'][i] if mode!='turn' else 0))<1e-5
  h=rig.pose.bones['J_Bip_C_Head']
  rot=rig.matrix_world.to_3x3()@h.matrix.to_3x3()@h.bone.matrix_local.to_3x3().inverted()
  angle=math.degrees(math.atan2(rot[1][0],rot[0][0]))
  assert abs(angle-motion[mode][i])<.01,(mode,i,angle,motion[mode][i])
  fabric=evaluated_surfaces(bpy.data.objects['Body'],{'top':'_Tops_','bottom':'_Bottoms_'})
  hair=evaluated_surfaces(bpy.data.objects['Hair'],{'back':'N00_000_Hair_00','front':'Nagi | Front locks'})
  hits=[len(a.overlap(b)) for a in hair.values() for b in fabric.values()]
  records.append([mode,i,round(angle,5),round(shut,5),*projected.ravel().round(3),*hits])
 print(mode,np.array([r[8] for r in records[-97:]])[[0,24,72,96]],np.max([r[-4:] for r in records[-97:]],0),flush=True)
with (tmp/'metrics.csv').open('w',newline='') as fp:csv.writer(fp).writerows(records)
