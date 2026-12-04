"""Compare rear and front hair surface intersections during a Blender head turn."""
import importlib
import math

import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree


def evaluated_surfaces(obj, groups):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
        material_names = [m.name for m in mesh.materials]
        triangles = {label: [] for label in groups}
        for face in mesh.loop_triangles:
            material = material_names[face.material_index]
            for label, token in groups.items():
                if token in material:
                    triangles[label].append(tuple(face.vertices))
                    break
        for label, faces in triangles.items():
            if not faces:
                raise RuntimeError(f"No faces found for {label} in {obj.name}")
        return {label: BVHTree.FromPolygons(points, faces, all_triangles=True)
                for label, faces in triangles.items()}
    finally:
        evaluated.to_mesh_clear()


def verify():
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    extension = arm.data.vrm_addon_extension
    addon = type(extension).__module__.split(".editor.", 1)[0]
    solver = importlib.import_module(addon + ".editor.spring_bone1.handler")
    head = arm.pose.bones[extension.vrm1.humanoid.human_bones.head.node.bone_name]
    head.rotation_mode = "QUATERNION"
    axis = arm.matrix_world.to_3x3() @ head.matrix.to_3x3()
    inverse_axis = axis.inverted()
    extension.spring_bone1.enable_animation = True
    clothes = evaluated_surfaces(bpy.data.objects["Body"], {"blouse":"_Tops_", "skirt":"_Bottoms_"})
    hair = bpy.data.objects["Hair"]
    groups = {"rear":"N00_000_Hair_00", "front":"Nagi | Front locks"}
    comparisons = [(lock, fabric) for lock in groups for fabric in clothes]
    contact_steps = dict.fromkeys(comparisons, 0)
    max_pairs = dict.fromkeys(comparisons, 0)
    for step in range(121):
        yaw = math.radians(15) * math.sin(step / 120 * 2 * math.pi)
        head.rotation_quaternion = (inverse_axis @ Matrix.Rotation(yaw, 3, "Z") @ axis).to_quaternion()
        bpy.context.view_layer.update()
        solver.update_pose_bone_rotations(bpy.context, 1 / 60)
        bpy.context.view_layer.update()
        moving = evaluated_surfaces(hair, groups)
        for pair in comparisons:
            lock, fabric = pair
            count = len(moving[lock].overlap(clothes[fabric]))
            contact_steps[pair] += bool(count)
            max_pairs[pair] = max(max_pairs[pair], count)
    print("CONTACT_STEPS", contact_steps)
    print("MAX_TRIANGLE_PAIRS", max_pairs)


if __name__ == "__main__":
    verify()
