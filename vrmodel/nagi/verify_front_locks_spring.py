"""Sample the front locks with the Blender VRM Add-on spring solver."""
import importlib
import math

import bpy
from mathutils import Matrix, Quaternion
from mathutils.bvhtree import BVHTree

arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
ext = arm.data.vrm_addon_extension
addon = type(ext).__module__.split(".editor.",1)[0]
handler = importlib.import_module(addon+".editor.spring_bone1.handler")
head = arm.pose.bones[ext.vrm1.humanoid.human_bones.head.node.bone_name]
head.rotation_mode = "QUATERNION"
axis = arm.matrix_world.to_3x3() @ head.matrix.to_3x3()
locks = [bone for bone in arm.pose.bones if "Nagi_FrontLock_" in bone.name]
assert len(locks)==8
for bone in locks:
    bone.rotation_mode = "QUATERNION"
ext.spring_bone1.enable_animation = True

def tree(obj, name):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        selected = [tuple(t.vertices) for t in mesh.loop_triangles
                    if name in mesh.materials[t.material_index].name]
        assert selected
        points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
        return BVHTree.FromPolygons(points, selected, all_triangles=True)
    finally:
        evaluated.to_mesh_clear()

hair = bpy.data.objects["Hair"]
body = bpy.data.objects["Body"]
targets = {"top":tree(body,"_Tops_"),"skirt":tree(body,"_Bottoms_")}
contact_frames = dict.fromkeys(targets, 0)
max_pairs = dict.fromkeys(targets, 0)
max_rot = 0
for frame in range(121):
    yaw = math.radians(15)*math.sin(frame / 120 * 2 * math.pi)
    head.rotation_quaternion = (axis.inverted() @ Matrix.Rotation(yaw,3,"Z") @ axis).to_quaternion()
    bpy.context.view_layer.update()
    handler.update_pose_bone_rotations(bpy.context, 1/60)
    bpy.context.view_layer.update()
    max_rot = max(max_rot,max(b.rotation_quaternion.rotation_difference(Quaternion()).angle for b in locks))
    moving = tree(hair,"Nagi | Front locks")
    for name, target in targets.items():
        count = len(moving.overlap(target))
        contact_frames[name] += bool(count)
        max_pairs[name] = max(max_pairs[name],count)
assert max_rot > .01
print("simulated_frames",121,"maximum_lock_rotation_deg",math.degrees(max_rot))
print("contact_frames",contact_frames,"max_surface_pairs",max_pairs)
