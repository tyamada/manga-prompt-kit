import sys,bpy
from pathlib import Path
tmp=Path(sys.argv[sys.argv.index('--')+1]).resolve()
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
keys=bpy.data.objects['Face'].data.shape_keys
for mode in sys.argv[sys.argv.index('--')+2:] or ['turn','continuity','matched']:
 for obj,kind in [(rig,'Rig'),(keys,'Face')]:
  obj.animation_data.action=bpy.data.actions['Nagi183-'+mode+'-'+kind]
 scene.frame_set(1)
 scene.render.filepath=str(tmp/(mode+'-####'))
 bpy.ops.render.render(animation=True)
