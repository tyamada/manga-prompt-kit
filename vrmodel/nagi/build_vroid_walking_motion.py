"""Bake Nagi walking at 60 Hz with a configurable head tilt."""
import argparse
import hashlib
import importlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

SOURCE_SHA = "6f47c02d0189d8733f2d01da19c6278dd19daf1265c3e9c0daaf403dac542806"
FPS = 60
CYCLE = 66
CYCLES = 3
SPEED = .70
STANCE = .60


def smooth(x):
    x = max(0, min(1, x))
    return x*x*(3-2*x)


def aim(obj, point):
    obj.rotation_euler = (point-obj.location).to_track_quat("-Z","Y").to_euler()


def bake(source, output, tilt, source_sha):
    if hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
        raise ValueError("Source VRM SHA-256 does not match")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    assert bpy.ops.import_scene.vrm(filepath=str(source)) == {"FINISHED"}
    scene = bpy.context.scene
    rig = next(obj for obj in scene.objects if obj.type == "ARMATURE")
    addon = rig.data.vrm_addon_extension
    refs = addon.vrm1.humanoid.human_bones
    package = type(addon).__module__.split(".editor.",1)[0]
    solver = importlib.import_module(package+".editor.spring_bone1.handler")
    spring = addon.spring_bone1
    basis = rig.matrix_world.to_3x3().copy()
    inverse = basis.inverted()
    origin = rig.location.copy()

    def bone(name):
        item = rig.pose.bones[getattr(refs,name).node.bone_name]
        item.rotation_mode = "QUATERNION"
        return item

    def turn(item, *angles):
        axis = basis @ item.bone.matrix_local.to_3x3()
        rotation = Matrix.Identity(3)
        for label, degrees in angles:
            rotation = Matrix.Rotation(math.radians(degrees),3,label) @ rotation
        item.rotation_quaternion = (axis.inverted() @ rotation @ axis).to_quaternion()

    hips, spine, chest, neck, head = map(bone, ("hips","spine","chest","neck","head"))
    legs = []
    arms = []
    for side in ("left","right"):
        thigh, shin, foot = (bone(side+"_"+part) for part in ("upper_leg","lower_leg","foot"))
        ankle = rig.matrix_world @ foot.head
        legs.append((thigh, shin, foot, ankle))
        shoulder, forearm = (bone(side+"_"+part) for part in ("upper_arm","lower_arm"))
        sign = 1 if (rig.matrix_world @ thigh.head).x > 0 else -1
        arms.append((sign, shoulder, forearm))
    animated = [hips,spine,chest,neck,head]+[item for _,*items in arms for item in items]
    animated += [item for thigh,shin,foot,_ in legs for item in (thigh,shin,foot)]
    animated += [rig.pose.bones[joint.node.bone_name] for chain in spring.springs for joint in list(chain.joints)[:-1]]
    animated = {item.name:item for item in animated}
    for item in animated.values():
        item.rotation_mode = "QUATERNION"

    camera = bpy.data.objects.new("Walking Review",bpy.data.cameras.new("Walking Review"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1.94
    for name, position, energy in (("Key",(-3,-4,6),2),("Fill",(3,4,3),.7)):
        light=bpy.data.objects.new(name,bpy.data.lights.new(name,"SUN"))
        scene.collection.objects.link(light)
        light.location=position
        light.data.energy=energy
        aim(light,Vector((0,0,.9)))
    scene.world.color = (.17,.17,.17)
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 12
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = 540
    scene.render.resolution_y = 640
    scene.render.film_transparent = True
    scene.frame_start, scene.frame_end, scene.render.fps = 1,CYCLE*CYCLES+1,FPS

    def steer(item, child, point):
        current = item.matrix.copy()
        target = rig.matrix_world.inverted() @ point - item.head
        alignment = (child.head-item.head).rotation_difference(target)
        item.matrix = Matrix.Translation(item.head) @ alignment.to_matrix().to_4x4() @ Matrix.Translation(-item.head) @ current
        bpy.context.view_layer.update()

    def leg_pose(leg, phase, travel):
        thigh, shin, foot, ankle = leg
        stride = SPEED*CYCLE/FPS
        half = stride*STANCE/2
        target = ankle.copy()
        if phase < STANCE:
            target.y += travel - half + stride*phase
            pitch = 0
        else:
            u = (phase-STANCE)/(1-STANCE)
            # Endpoint derivatives match the constant speed of the planted foot.
            bow = u*(1-u)*(1-2*u)
            target.y += travel + half - 2*half*smooth(u) + stride*(1-STANCE)*bow
            target.z += .105*math.sin(math.pi*u)**2
            pitch = 15*math.sin(2*math.pi*u)
        for item in (thigh, shin, foot):
            item.location = (0, 0, 0)
            item.rotation_quaternion = (1, 0, 0, 0)
            item.scale = (1, 1, 1)
        bpy.context.view_layer.update()
        hip = rig.matrix_world @ thigh.head
        axis = target-hip
        a = (basis @ (shin.head-thigh.head)).length
        b = (basis @ (foot.head-shin.head)).length
        distance = axis.length
        if distance >= a+b:
            raise ValueError(f"Unreachable ankle target: {distance:.4f} >= {a+b:.4f}")
        direction = axis.normalized()
        plane = Vector((0,-1,0))
        outward = (plane-direction*plane.dot(direction)).normalized()
        length = (a*a-b*b+distance*distance)/(2*distance)
        knee = hip + direction*length + outward*math.sqrt(max(0,a*a-length*length))
        steer(thigh,shin,knee)
        steer(shin,foot,target)
        rest = (basis @ foot.bone.matrix_local.to_3x3()).to_quaternion()
        desired = Matrix.Rotation(math.radians(pitch),3,"X").to_quaternion() @ rest
        world_ankle = rig.matrix_world @ foot.head
        foot.matrix = Matrix.Translation(foot.head) @ (inverse @ desired.to_matrix()).to_4x4()
        bpy.context.view_layer.update()
        assert (world_ankle-target).length < .012, (world_ankle, target)
        return phase < STANCE, target, world_ankle

    markers = [(1,"Walk start"),(34,"Head tilt starts"),(67,"Peak tilt"),(133,"Release tilt"),(166,"Head level"),(199,"Walk end")]
    for frame,label in markers:
        scene.timeline_markers.new(label,frame=frame)

    samples = []
    foot_checks = []
    spring.enable_animation = True
    try:
        for step in range(scene.frame_end):
            frame = step+1
            travel = -SPEED*step/FPS
            angle = math.tau*step/CYCLE
            envelope = smooth((frame-34)/33) * (1-smooth((frame-133)/33))
            rig.location = origin + Vector((.012*math.sin(angle),travel,-.068-.013*math.cos(2*angle)))
            turn(hips,("Z",5*math.cos(angle)),("Y",2*math.sin(angle)))
            turn(spine,("Z",-4*math.cos(angle)))
            turn(chest,("Z",-7*math.cos(angle)),("X",2))
            turn(neck,("Y",tilt*3/11*envelope))
            turn(head,("Y",tilt*8/11*envelope))
            for sign, upper, lower in arms:
                turn(upper,("Y",sign*76),("X",sign*21*math.cos(angle)))
                turn(lower,("Z",sign*-13))
            bpy.context.view_layer.update()
            contacts = [leg_pose(leg,(step/CYCLE+offset)%1,travel)
                        for leg,offset in zip(legs,(0,.5))]
            solver.update_pose_bone_rotations(bpy.context,1/FPS)
            samples.append((rig.location.copy(),{name:item.rotation_quaternion.copy() for name,item in animated.items()}))
            foot_checks.append(contacts)
    finally:
        spring.enable_animation = False

    for frame,(location,rotations) in enumerate(samples,1):
        rig.location=location
        rig.keyframe_insert(data_path="location",frame=frame)
        for name,rotation in rotations.items():
            item=animated[name]
            item.rotation_quaternion=rotation
            item.keyframe_insert(data_path="rotation_quaternion",frame=frame)
    for frame,(location,_) in enumerate(samples,1):
        target=Vector((0,location.y,.85))
        camera.location=target+Vector((2.5,-3.8,.36))
        aim(camera,target)
        camera.keyframe_insert(data_path="location",frame=frame)
        camera.keyframe_insert(data_path="rotation_euler",frame=frame)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
    scene.frame_set(84)
    scene.render.filepath="//walk.png"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
    max_error=max((target-ankle).length for sample in foot_checks for _,target,ankle in sample)
    stance_slip=max((previous[2]-current[2]).length
                    for a,b in zip(foot_checks,foot_checks[1:])
                    for previous,current in zip(a,b) if previous[0] and current[0])
    output.with_suffix(".gait.json").write_text(json.dumps({
        "source_sha256":source_sha,"tilt_degrees":tilt,"fps":FPS,"frames":scene.frame_end,
        "cycles":CYCLES,"seconds_per_cycle":CYCLE/FPS,"speed_m_s":SPEED,"stance_fraction":STANCE,
        "max_ankle_target_error_m":max_error,"max_stance_slip_per_frame_m":stance_slip
    },indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--tilt",type=float,required=True)
    parser.add_argument("--source-sha", default=SOURCE_SHA)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bake(**vars(args))
