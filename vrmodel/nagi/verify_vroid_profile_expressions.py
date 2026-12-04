import json
import math
import struct
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

source, out = map(Path, sys.argv[sys.argv.index("--")+1:])
out.mkdir(exist_ok=True)
raw = source.read_bytes()
size = struct.unpack_from("<I", raw, 12)[0]
data = json.loads(raw[20:20+size])
vrm = data["extensions"]["VRMC_vrm"]
assert vrm["specVersion"] == "1.0"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
assert bpy.ops.import_scene.vrm(filepath=str(source)) == {"FINISHED"}
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == "ARMATURE")
extension = arm.data.vrm_addon_extension.vrm1
expressions = extension.expressions.all_name_to_expression_dict()
custom = ("nagiInterest", "nagiSerious", "nagiQuestioning")
names = ("happy", "surprised", "sad", "blink", "aa", "ih", "ou", "ee", "oh") + custom
for name in names:
    assert expressions[name].morph_target_binds, name
meshes = [o for o in scene.objects if o.type == "MESH"]
points = [o.matrix_world @ Vector(p) for o in meshes for p in o.bound_box]
bottom, top = min(p.z for p in points), max(p.z for p in points)
height = top-bottom
bones = extension.humanoid.human_bones
head = arm.matrix_world @ arm.data.bones[bones.head.node.bone_name].head_local
for side in (bones.left_upper_arm, bones.right_upper_arm):
    bone = arm.pose.bones[side.node.bone_name]
    sign = 1 if (arm.matrix_world @ bone.head).x > 0 else -1
    axis = arm.matrix_world.to_3x3() @ bone.matrix.to_3x3()
    bone.rotation_mode = "QUATERNION"
    bone.rotation_quaternion = (axis.inverted() @ Matrix.Rotation(math.radians(sign * 63), 3, "Y") @ axis).to_quaternion()

camera_data = bpy.data.cameras.new("Review Camera")
camera = bpy.data.objects.new("Review Camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera_data.type = "ORTHO"

def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()

def light(name, location, energy):
    lamp = bpy.data.lights.new(name, "SUN")
    lamp.energy = energy
    obj = bpy.data.objects.new(name, lamp)
    scene.collection.objects.link(obj)
    obj.location = location
    aim(obj, (0,0,0.9))

light("Key", (-3,-4,6), 2.0)
light("Fill", (3,4,3), 0.65)
scene.world.color = (0.17,0.17,0.17)
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 12
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = True

def pose(values):
    targets = {}
    for name in names:
        for bind in expressions[name].morph_target_binds:
            obj = bpy.data.objects[bind.node.mesh_object_name]
            key = obj.data.shape_keys.key_blocks[bind.index]
            ident = (obj.name, key.name)
            targets[ident] = targets.get(ident, 0) + bind.weight * values.get(name, 0)
    for (obj, key), val in targets.items():
        bpy.data.objects[obj].data.shape_keys.key_blocks[key].value = min(1.0, val)
    bpy.context.view_layer.update()

def render(name, degrees, close=False):
    angle = math.radians(degrees)
    point = Vector((0, 0, head.z + height*0.048 if close else (top+bottom)/2))
    camera.location = point + Vector((3*math.sin(angle), -3*math.cos(angle), 0))
    aim(camera, point)
    camera_data.ortho_scale = height*(0.24 if close else 1.10)
    scene.render.resolution_x = 400 if close else 460
    scene.render.resolution_y = 400 if close else 640
    scene.render.filepath = str(out / (name+".png"))
    print("RENDERING", name, flush=True)
    if not (out / (name + ".png")).exists(): bpy.ops.render.render(write_still=True)

pose({})
for name, angle in (("front",0),("three-quarter",35),("side",90),("back",180)):
    render(name, angle)
cases = {
    "neutral": {}, "smile": {"happy":.65}, "surprise":{"surprised":.65},
    "troubled":{"sad":.7}, "half-blink":{"blink":.5}, "closed":{"blink":1},
}
vowels = ("aa", "ih", "ou", "ee", "oh")
cases.update({name: {name: 1} for name in vowels + custom})
for expression in ("happy", "surprised", "sad") + custom:
    weight = 1 if expression in custom else .65
    for vowel in vowels:
        cases[f"{expression}-{vowel}"] = {expression: weight, vowel: .85}
        cases[f"{expression}-blink-{vowel}"] = {expression: weight, "blink": 1, vowel: .85}
for name, values in cases.items():
    pose(values)
    render(name, 0, True)
for name in ("neutral", "smile", "surprise") + custom:
    pose(cases[name])
    render(name + "-oblique", 30, True)
pose({})
render("neutral", 0, True)
scene.render.filepath = "//review.png"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out / "nagi-vroid-v01-alpha09-review.blend"))
report = {"blender": bpy.app.version_string, "spec": vrm["specVersion"],
          "meta": vrm["meta"], "morph_tests": cases,
          "override_modes": {n: {k: getattr(expressions[n], k)
                                 for k in ("override_blink", "override_mouth", "override_look_at")}
                             for n in names}}
(out / "verification.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
