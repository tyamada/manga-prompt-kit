import argparse
import json
import math
import struct
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

parser = argparse.ArgumentParser(description="Bake Nagi's profile expression motion in Blender.")
parser.add_argument("source", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--roll-scale", type=float, default=1.0)
parser.add_argument("--output-stem", default="nagi-vroid-v01-alpha10")
parser.add_argument("--no-render", action="store_true")
parser.add_argument("--body-motion", choices=("arm", "twist", "bend", "combined"))
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source, out = args.source, args.out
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
relaxed_arms = {}
for side in (bones.left_upper_arm, bones.right_upper_arm):
    bone = arm.pose.bones[side.node.bone_name]
    sign = 1 if (arm.matrix_world @ bone.head).x > 0 else -1
    axis = arm.matrix_world.to_3x3() @ bone.matrix.to_3x3()
    bone.rotation_mode = "QUATERNION"
    bone.rotation_quaternion = (axis.inverted() @ Matrix.Rotation(math.radians(sign * 63), 3, "Y") @ axis).to_quaternion()
    relaxed_arms[sign] = (bone, axis)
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

def pose(values, frame):
    targets = {}
    for name in names:
        for bind in expressions[name].morph_target_binds:
            obj = bpy.data.objects[bind.node.mesh_object_name]
            key = obj.data.shape_keys.key_blocks[bind.index]
            ident = (obj.name, key.name)
            targets[ident] = targets.get(ident, 0) + bind.weight * values.get(name, 0)
    for (obj, key), val in targets.items():
        block = bpy.data.objects[obj].data.shape_keys.key_blocks[key]
        block.value = min(1.0, val)
        block.keyframe_insert(data_path="value", frame=frame)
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

import importlib

addon = arm.data.vrm_addon_extension
package = type(addon).__module__.split(".editor.", 1)[0]
solver = importlib.import_module(package + ".editor.spring_bone1.handler")
spring = addon.spring_bone1

def rig_bone(ref):
    bone = arm.pose.bones[ref.node.bone_name]
    bone.rotation_mode = "QUATERNION"
    axis = arm.matrix_world.to_3x3() @ bone.matrix.to_3x3()
    return bone, axis

def turn(pair, degrees, axis_name):
    bone, basis = pair
    bone.rotation_quaternion = (basis.inverted() @
                                Matrix.Rotation(math.radians(degrees), 3, axis_name) @ basis).to_quaternion()

head_rig = rig_bone(bones.head)
neck_rig = rig_bone(bones.neck)
eyes = [rig_bone(ref) for ref in (bones.left_eye, bones.right_eye)]
body_tracks = []
if args.body_motion:
    side = -1 if args.roll_scale > 0 else 1
    if args.body_motion in ("arm", "combined"):
        body_tracks.append((relaxed_arms[side], "Y", side * 63, side * 18))
    for ref, twist, bend in ((bones.spine, 8, 6), (bones.chest, 12, 9)):
        if args.body_motion == "twist":
            body_tracks.append((rig_bone(ref), "Z", 0, twist * side))
        elif args.body_motion == "bend":
            body_tracks.append((rig_bone(ref), "X", 0, bend))
        elif args.body_motion == "combined":
            body_tracks.append((rig_bone(ref), "XZ", 0, (bend, twist * side)))

animated = {bone.name: bone for bone, _ in [head_rig, neck_rig, *eyes]}
animated.update({bone.name: bone for (bone, _), _, _, _ in body_tracks})
for chain in spring.springs:
    for joint in list(chain.joints)[:-1]:
        name = joint.node.bone_name
        animated[name] = arm.pose.bones[name]

# Frame, label, expression weights, eye yaw, head roll, neck roll.
beats = [
    (1, "Neutral", {}, 0, 0, 0),
    (29, "Interest", {"nagiInterest": 1}, 11, 0, 0),
    (39, "Interest blink", {"nagiInterest": 1, "blink": 1}, 11, 0, 0),
    (45, "Interest returns", {"nagiInterest": 1}, 11, 0, 0),
    (63, "Serious", {"nagiSerious": 1}, 0, 0, 0),
    (84, "Questioning", {"nagiQuestioning": 1}, 0, -8, -3),
    (94, "Questioning vowel", {"nagiQuestioning": 1, "oh": .85}, 0, -8, -3),
    (101, "Questioning vowel and blink", {"nagiQuestioning": 1, "oh": .85, "blink": 1}, 0, -8, -3),
    (110, "Questioning returns", {"nagiQuestioning": 1}, 0, -8, -3),
    (145, "Neutral return", {}, 0, 0, 0),
]

def smooth(fraction):
    return fraction * fraction * (3 - 2 * fraction)

for frame, label, values, *_ in beats:
    scene.timeline_markers.new(label, frame=frame)
    pose(values, frame)

spring.enable_animation = True
rotations = {name: [] for name in animated}
for start, end in zip(beats, beats[1:]):
    for frame in range(start[0], end[0]):
        progress = smooth((frame - start[0]) / (end[0] - start[0]))
        gaze, tilt, neck_tilt = [a + (b-a)*progress for a,b in zip(start[3:], end[3:])]
        turn(head_rig, tilt * args.roll_scale, "Y")
        turn(neck_rig, neck_tilt * args.roll_scale, "Y")
        for eye in eyes:
            turn(eye, gaze, "Z")
        if args.body_motion:
            amount = tilt / -8
            for track, axis_name, start_angle, end_angle in body_tracks:
                if axis_name == "XZ":
                    bone, basis = track
                    bend, twist = end_angle
                    rotation = (Matrix.Rotation(math.radians(twist * amount), 3, "Z") @
                                Matrix.Rotation(math.radians(bend * amount), 3, "X"))
                    bone.rotation_quaternion = (basis.inverted() @ rotation @ basis).to_quaternion()
                else:
                    turn(track, start_angle + (end_angle - start_angle) * amount, axis_name)
        bpy.context.view_layer.update()
        solver.update_pose_bone_rotations(bpy.context, 1/60)
        for name, bone in animated.items():
            rotations[name].append(bone.rotation_quaternion.copy())
spring.enable_animation = False
for name, samples in rotations.items():
    bone = animated[name]
    for frame, rotation in enumerate(samples, start=1):
        bone.rotation_quaternion = rotation
        bone.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    bone.keyframe_insert(data_path="rotation_quaternion", frame=145)

scene.frame_start, scene.frame_end, scene.render.fps = 1, 145, 60
shots = [(1, "neutral"), (29, "interest"), (39, "interest-blink"),
         (63, "serious"), (84, "questioning"), (94, "questioning-vowel"),
         (101, "questioning-blink-vowel"), (145, "neutral-return")]
if args.no_render:
    shots = []
    target = Vector((0, 0, 1.14 if args.body_motion else 1.43))
    camera.location = target + Vector((0, -3, 0))
    aim(camera, target)
    camera_data.ortho_scale = 1.15 if args.body_motion else .55
    scene.render.resolution_x = scene.render.resolution_y = 640
    scene.frame_set(84)
else:
    for frame, name in shots:
        scene.frame_set(frame)
        render(name, 0, True)
    for frame, name in ((29, "interest"), (84, "questioning"), (101, "questioning-blink-vowel")):
        scene.frame_set(frame)
        render(name + "-oblique", 30, True)
    scene.frame_set(29)
scene.render.filepath = "//review.png"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{args.output_stem}-motion.blend"))
(out / f"{args.output_stem}-verification.json").write_text(json.dumps({
    "blender": bpy.app.version_string, "vrm_version": vrm["meta"]["version"],
    "frames": scene.frame_end, "fps": scene.render.fps, "animated_bones": len(animated),
    "beat_fields": ["frame", "label", "expressions", "eye_yaw", "head_roll", "neck_roll"],
    "beats": [(frame, label, values, gaze, tilt * args.roll_scale, neck_tilt * args.roll_scale)
              for frame, label, values, gaze, tilt, neck_tilt in beats],
    "front_shots": shots,
    **({"body_motion": args.body_motion,
        "body_tracks": [{"bone": bone.name, "rotation_axes": axis, "start_degrees": start, "peak_degrees": end}
                        for (bone, _), axis, start, end in body_tracks]} if args.body_motion else {}),
}, indent=2), encoding="utf-8")
