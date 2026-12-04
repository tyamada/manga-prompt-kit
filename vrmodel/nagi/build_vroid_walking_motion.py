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
IDLE_FRAMES = 24
SHIFT_FRAMES = 14
FIRST_SWING_FRAMES = 24
START_PREFIX = IDLE_FRAMES + SHIFT_FRAMES + FIRST_SWING_FRAMES
STOP_START = 2 * CYCLE
STOP_FRAMES = 36
STOP_SETTLE = 42
CATCH_UP_DELAY = 7
CATCH_UP_FRAMES = 27
TURN_START_M = .32
TURN_LENGTH_M = .92
TURN_SAMPLES = 230


def smooth(x):
    x = max(0, min(1, x))
    return x*x*(3-2*x)


class WalkingPath:
    """Map straight gait coordinates onto a turn with smooth entry and exit."""

    def __init__(self, degrees):
        self.angle = math.radians(degrees)
        self.interval = TURN_LENGTH_M / TURN_SAMPLES
        self.centers = [Vector((0, -TURN_START_M, 0))]
        for segment in range(TURN_SAMPLES):
            heading = self.heading(TURN_START_M + self.interval*(segment+.5))
            tangent = Vector((math.sin(heading), -math.cos(heading), 0))
            self.centers.append(self.centers[-1] + self.interval*tangent)

    def heading(self, distance):
        return self.angle * smooth((distance-TURN_START_M)/TURN_LENGTH_M)

    def map(self, point, origin):
        local = point-origin
        distance = -local.y
        if not self.angle or distance <= TURN_START_M:
            return point, 0.0
        heading = self.heading(distance)
        segment = (distance-TURN_START_M)/self.interval
        if segment < TURN_SAMPLES:
            index = int(segment)
            center = self.centers[index].lerp(self.centers[index+1], segment-index)
        else:
            tangent = Vector((math.sin(heading), -math.cos(heading), 0))
            center = self.centers[-1] + (distance-TURN_START_M-TURN_LENGTH_M)*tangent
        lateral = Vector((local.x*math.cos(heading), local.x*math.sin(heading), local.z))
        return origin+center+lateral, heading


def aim(obj, point):
    obj.rotation_euler = (point-obj.location).to_track_quat("-Z","Y").to_euler()


def bake(source, output, tilt, source_sha, from_stand, lead_foot, to_stand=False, turn_degrees=0):
    if hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
        raise ValueError("Source VRM SHA-256 does not match")
    if not -45 <= turn_degrees <= 45 or (turn_degrees and not (from_stand and to_stand)):
        raise ValueError("Use a turn of up to 45 degrees with both transitions")
    path = WalkingPath(turn_degrees)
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
    rig.rotation_mode = "QUATERNION"
    initial_orientation = rig.rotation_quaternion.copy()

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
    prefix = START_PREFIX if from_stand or to_stand else 0
    hidden_prefix = prefix if to_stand and not from_stand else 0
    walk_offset = prefix-hidden_prefix
    entry_travel = (SPEED*CYCLE/FPS) * (STANCE/2 - .5) if prefix else 0
    phase_offsets = (0, .5) if lead_foot == "left" else (.5, 0)
    mirror = 1 if lead_foot == "left" else -1
    support_sign = arms[phase_offsets.index(.5)][0]
    walk_end = STOP_START + STOP_FRAMES + STOP_SETTLE if to_stand else CYCLE*CYCLES
    scene.frame_start, scene.frame_end, scene.render.fps = 1, prefix+walk_end+1-hidden_prefix, FPS

    def steer(item, child, point):
        current = item.matrix.copy()
        target = rig.matrix_world.inverted() @ point - item.head
        alignment = (child.head-item.head).rotation_difference(target)
        item.matrix = Matrix.Translation(item.head) @ alignment.to_matrix().to_4x4() @ Matrix.Translation(-item.head) @ current
        bpy.context.view_layer.update()

    def leg_pose(leg, phase, travel, first_step=None, stop_step=None):
        thigh, shin, foot, ankle = leg
        stride = SPEED*CYCLE/FPS
        half = stride*STANCE/2
        target = ankle.copy()
        planted = phase < STANCE
        if stop_step is not None:
            braking, elapsed = stop_step
            # Keep the braking foot planted after it lands. The other foot
            # lifts and steps up beside it while the pelvis decelerates.
            brake_y = entry_travel - SPEED*STOP_START/FPS - half
            if braking:
                target.y += brake_y
                pitch = 0
                planted = True
            else:
                progress = max(0, min(1, (elapsed-CATCH_UP_DELAY)/CATCH_UP_FRAMES))
                trailing_y = brake_y + stride/2
                target.y += trailing_y + (brake_y-trailing_y)*smooth(progress)
                target.z += .074*math.sin(math.pi*progress)**2
                pitch = 10*math.sin(2*math.pi*progress)
                planted = progress in (0, 1)
        elif first_step is not None:
            leading, progress = first_step
            pitch = 0
            planted = not leading or progress <= 0
            if leading:
                target.y -= stride/2 * smooth(progress)
                target.z += .075 * math.sin(math.pi * progress)**2
                pitch = 12 * math.sin(2 * math.pi * progress)
        elif phase < STANCE:
            target.y += travel - half + stride*phase
            pitch = 0
        else:
            u = (phase-STANCE)/(1-STANCE)
            # Endpoint derivatives match the constant speed of the planted foot.
            bow = u*(1-u)*(1-2*u)
            target.y += travel + half - 2*half*smooth(u) + stride*(1-STANCE)*bow
            target.z += .105*math.sin(math.pi*u)**2
            pitch = 15*math.sin(2*math.pi*u)
        target, foot_heading = path.map(target, origin)
        foot_yaw = Matrix.Rotation(foot_heading, 3, "Z").to_quaternion()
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
        plane = root_yaw @ Vector((0,-1,0))
        outward = (plane-direction*plane.dot(direction)).normalized()
        length = (a*a-b*b+distance*distance)/(2*distance)
        knee = hip + direction*length + outward*math.sqrt(max(0,a*a-length*length))
        steer(thigh,shin,knee)
        steer(shin,foot,target)
        rest = (basis @ foot.bone.matrix_local.to_3x3()).to_quaternion()
        desired = foot_yaw @ Matrix.Rotation(math.radians(pitch),3,"X").to_quaternion() @ rest
        world_ankle = rig.matrix_world @ foot.head
        foot.matrix = Matrix.Translation(foot.head) @ (inverse @ root_yaw.inverted().to_matrix() @ desired.to_matrix()).to_4x4()
        bpy.context.view_layer.update()
        assert (world_ankle-target).length < .012, (world_ankle, target)
        return planted, target, world_ankle, foot_heading

    markers = [(1,"Walk start"),(34,"Head tilt starts"),(67,"Peak tilt"),(133,"Release tilt"),(166,"Head level"),(199,"Walk end")]
    if from_stand:
        markers = [(1, "Standing"), (IDLE_FRAMES+1, "Weight shift / tilt starts"),
                   (IDLE_FRAMES+SHIFT_FRAMES+1, "First swing"), (53, "Peak tilt"),
                   (prefix+1, "First landing / gait cycle")]
        if not to_stand:
            markers.extend([(prefix+133, "Release tilt"), (prefix+166, "Head level"),
                            (scene.frame_end, "Walk end")])
    if to_stand:
        if not from_stand:
            markers = [(1, "Walking")]
        markers.extend([
            (walk_offset+STOP_START+1, f"{lead_foot.title()} braking foot lands"),
            (walk_offset+STOP_START+CATCH_UP_DELAY+1, "Catch-up swing"),
            (walk_offset+STOP_START+CATCH_UP_DELAY+CATCH_UP_FRAMES+1, "Feet together"),
            (walk_offset+STOP_START+STOP_FRAMES+1, "Standing / springs settle"),
        ])
    turn_frames = None
    if turn_degrees:
        turn_frames = [walk_offset+1+math.ceil((distance+entry_travel)*FPS/SPEED)
                       for distance in (TURN_START_M, TURN_START_M+TURN_LENGTH_M)]
        direction = "left" if turn_degrees > 0 else "right"
        markers.extend([(turn_frames[0], f"Turn {direction} begins"),
                        (turn_frames[1], "New heading")])
    for frame,label in markers:
        scene.timeline_markers.new(label,frame=frame)

    samples = []
    foot_checks = []
    spring.enable_animation = True
    try:
        # When requested, simulate the hidden walking start before recording.
        for step in range(scene.frame_end+hidden_prefix):
            frame = step+1
            walking = step >= prefix
            walk_step = max(0, step-prefix)
            travel = entry_travel - SPEED*walk_step/FPS
            angle = math.tau*walk_step/CYCLE
            blend = 1.0
            sway = mirror*.012*math.sin(angle)
            first_progress = 0.0
            if not walking:
                transfer = max(0, (step-IDLE_FRAMES)/(SHIFT_FRAMES+FIRST_SWING_FRAMES))
                blend = smooth(transfer)
                # Cubic Hermite joins forward travel to the cycle at matching speed.
                end_velocity = -SPEED*(SHIFT_FRAMES+FIRST_SWING_FRAMES)/FPS
                travel = entry_travel*blend + end_velocity*(transfer**3-transfer**2)
                sway = support_sign*.043*math.sin(math.pi*transfer)**2
                first_progress = max(0, (step-IDLE_FRAMES-SHIFT_FRAMES)/FIRST_SWING_FRAMES)
            envelope = (smooth((frame-25)/28) if prefix else smooth((frame-34)/33))
            stopping = to_stand and walk_step >= STOP_START
            if stopping:
                elapsed = walk_step-STOP_START
                progress = min(1, elapsed/STOP_FRAMES)
                travel = entry_travel - SPEED*(STOP_START+STOP_FRAMES*(progress-progress**2/2))/FPS
                angle = math.tau*STOP_START/CYCLE
                blend = 1-smooth((elapsed-4)/(STOP_FRAMES-4))
                lateral = arms[phase_offsets.index(0)][0]
                # Match the incoming gait sway velocity before shifting over
                # the braking foot and returning between the feet.
                sway = (mirror*.012*math.tau*STOP_FRAMES/CYCLE
                        * progress*(1-progress)**2
                        + lateral*.028*math.sin(math.pi*progress)**2)
            if not to_stand:
                envelope *= 1-smooth((frame-prefix-133)/33)
            drop = -.006 + blend*(-.062-.013*math.cos(2*angle))
            rig.location, heading = path.map(origin + Vector((sway,travel,drop)), origin)
            root_yaw = Matrix.Rotation(heading, 3, "Z").to_quaternion()
            rig.rotation_quaternion = root_yaw @ initial_orientation
            turn(hips,("Z",mirror*5*blend*math.cos(angle)),("Y",mirror*2*blend*math.sin(angle)))
            turn(spine,("Z",-mirror*4*blend*math.cos(angle)))
            turn(chest,("Z",-mirror*7*blend*math.cos(angle)),("X",2*blend))
            turn(neck,("Y",tilt*3/11*envelope))
            turn(head,("Y",tilt*8/11*envelope))
            for sign, upper, lower in arms:
                turn(upper,("Y",sign*76),("X",mirror*sign*21*blend*math.cos(angle)))
                turn(lower,("Z",sign*-13))
            bpy.context.view_layer.update()
            contacts = [
                leg_pose(leg,(walk_step/CYCLE+offset)%1,travel,
                         None if walking else (offset==0,first_progress),
                         (offset==0,elapsed) if stopping else None)
                for leg,offset in zip(legs,phase_offsets)
            ]
            solver.update_pose_bone_rotations(bpy.context,1/FPS)
            if step < hidden_prefix:
                continue
            samples.append((rig.location.copy(),rig.rotation_quaternion.copy(),
                            {name:item.rotation_quaternion.copy() for name,item in animated.items()}))
            foot_checks.append(contacts)
    finally:
        spring.enable_animation = False

    for frame,(location,orientation,rotations) in enumerate(samples,1):
        rig.location=location
        rig.keyframe_insert(data_path="location",frame=frame)
        if turn_degrees:
            rig.rotation_quaternion = orientation
            rig.keyframe_insert(data_path="rotation_quaternion",frame=frame)
        for name,rotation in rotations.items():
            item=animated[name]
            item.rotation_quaternion=rotation
            item.keyframe_insert(data_path="rotation_quaternion",frame=frame)
    for frame,(location,orientation,_) in enumerate(samples,1):
        target=Vector((location.x if turn_degrees else 0,location.y,.85))
        camera.location=target+(orientation @ initial_orientation.inverted()) @ Vector((2.5,-3.8,.36))
        aim(camera,target)
        camera.keyframe_insert(data_path="location",frame=frame)
        camera.keyframe_insert(data_path="rotation_euler",frame=frame)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
    scene.frame_set(walk_offset+STOP_START+22 if to_stand else prefix+22 if from_stand else 84)
    scene.render.filepath="//walk.png"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
    max_error=max((target-ankle).length for sample in foot_checks for _,target,ankle,_ in sample)
    stance_slip=max((previous[2]-current[2]).length
                    for a,b in zip(foot_checks,foot_checks[1:])
                    for previous,current in zip(a,b) if previous[0] and current[0])
    stance_yaw_slip=max(abs(previous[3]-current[3])
                       for a,b in zip(foot_checks,foot_checks[1:])
                       for previous,current in zip(a,b) if previous[0] and current[0])
    output.with_suffix(".gait.json").write_text(json.dumps({
        "source_sha256":source_sha,"tilt_degrees":tilt,"fps":FPS,"frames":scene.frame_end,
        "spring_preroll_frames":hidden_prefix,
        "turn_degrees":turn_degrees,"turn_frames":turn_frames,
        "max_stance_yaw_slip_per_frame_degrees":math.degrees(stance_yaw_slip),
        "to_stand":to_stand,"braking_foot":lead_foot if to_stand else None,
        "brake_landing_frame":walk_offset+STOP_START+1 if to_stand else None,
        "catch_up_landing_frame":walk_offset+STOP_START+CATCH_UP_DELAY+CATCH_UP_FRAMES+1 if to_stand else None,
        "standing_frame":walk_offset+STOP_START+STOP_FRAMES+1 if to_stand else None,
        "from_stand":from_stand,"lead_foot":lead_foot,"first_swing_frame":IDLE_FRAMES+SHIFT_FRAMES+1 if from_stand else None,
        "first_landing_frame":prefix+1 if from_stand else None,"cycles":STOP_START//CYCLE if to_stand else CYCLES,"seconds_per_cycle":CYCLE/FPS,"speed_m_s":SPEED,"stance_fraction":STANCE,
        "max_ankle_target_error_m":max_error,"max_stance_slip_per_frame_m":stance_slip
    },indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--tilt",type=float,required=True)
    parser.add_argument("--source-sha", default=SOURCE_SHA)
    parser.add_argument("--from-stand", action="store_true", help="Include the transition from standing to walking")
    parser.add_argument("--to-stand", action="store_true", help="Include the transition from walking to standing")
    parser.add_argument("--turn-degrees", type=float, default=0, help="Heading change in degrees (positive left)")
    parser.add_argument("--lead-foot", choices=("left", "right"), default="left")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bake(**vars(args))
