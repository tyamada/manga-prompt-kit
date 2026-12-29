import bpy,json,csv,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
j=json.loads((root/'skeleton.json').read_text())['j']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
arm=bpy.data.armatures.new('Nagi169')
obj=bpy.data.objects.new('Nagi Base v5',arm)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
obj.show_in_front=True
arm.display_type='STICK'
bpy.ops.object.mode_set(mode='EDIT')
def pos(n): return Vector(j[n]['p'])/100
def build(n):
    p=j[n]['parent']
    if not p or n in arm.edit_bones:return
    build(p)
    b=arm.edit_bones.new(n)
    b.head,b.tail=pos(p),pos(n)
    if j[p]['parent']:
        b.parent=arm.edit_bones[p]
        b.use_connect=True
    b.align_roll(Vector((0,-1,0) if abs(b.vector.normalized().y)<.92 else (0,0,1)))
    b.use_deform=j[n]['type'] not in ['height','landmark','contact']
for n in j:build(n)
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones:b['source_type']=j[b.name]['type']
path=str(root/'nagi169.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
bones=bpy.data.armatures['Nagi169'].bones
assert len(bones)==len(j)-1
with (root/'readback.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['end','start','cm','delta_mm','gap_mm','tail_mm'])
    for b in bones:
        n=b.name
        p=j[n]['parent']
        assert (b.parent.name if b.parent else 'Base')==p and (b.use_connect or p=='Base')
        gap=(b.head_local-(b.parent.tail_local if b.parent else pos(p))).length*1000
        err=abs(b.length*100-j[n]['cm'])*10
        tail=(b.tail_local-pos(n)).length*1000
        assert max(err,gap,tail)<.001 and b.length>0
        out.writerow([n,p,b.length*100,err,gap,tail])
print('verified',len(bones))
