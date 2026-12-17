"""Run in Blender 5.3 with v02-alpha02-review.blend open and nagi-vroid-v02-alpha02.vrm alongside."""
import importlib, json, math, struct
from pathlib import Path
import bpy
from mathutils import Matrix

root = Path(__file__).resolve().parent
raw = (root/'nagi-vroid-v02-alpha02.vrm').read_bytes()
doc = json.loads(raw[20:20+struct.unpack_from('<I', raw, 12)[0]])
presets = doc['extensions']['VRMC_vrm']['expressions']['preset']
scene = bpy.context.scene
rig = next(o for o in scene.objects if o.type == 'ARMATURE')
ext = rig.data.vrm_addon_extension
human = ext.vrm1.humanoid.human_bones
solver = importlib.import_module(type(ext).__module__.split('.editor.')[0]+'.editor.spring_bone1.handler')
spring = ext.spring_bone1
scene.frame_start, scene.frame_end, scene.render.fps = 1, 192, 24
scene.render.fps_base = 1
scene.render.resolution_percentage=100
scene.camera.location = (0,-3,1.325)
scene.camera.rotation_euler = (math.pi/2,0,0)
scene.camera.data.ortho_scale = .87
tree = scene.world.node_tree
bg = next(n for n in tree.nodes if n.type == 'BACKGROUND')
light = tree.nodes.new('ShaderNodeLightPath')
mix = tree.nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value = bg.inputs[0].default_value[:]
mix.inputs[2].default_value = (.78,.84,.93,1)
tree.links.new(light.outputs[0],mix.inputs[0])
tree.links.new(mix.outputs[0],bg.inputs[0])
scene.render.filepath = '//front/nagi-'
scene.render.resolution_x = scene.render.resolution_y = 720
scene.render.film_transparent = False
scene.eevee.taa_render_samples = 8
scene.render.image_settings.file_format = 'PNG'
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.color_type = 'TEXTURE'
        space.region_3d.view_perspective = 'CAMERA'
for frame,label in [(1,'正面'),(32,'右向き・笑顔'),(61,'まばたき'),(86,'左向き・驚き'),
                    (110,'首を傾げる・困り顔'),(135,'正面に戻る'),(150,'うなずき'),(169,'笑顔'),(186,'静止')]:
    scene.timeline_markers.new(label,frame=frame)

def curve(t, *points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if a <= t <= b:
            f = (t-a)/(b-a)
            return x+(y-x)*f*f*(3-2*f)
    return 0.

keys = bpy.data.objects['Face'].data.shape_keys.key_blocks
for t in range(1,193):
    blink = sum(curve(t,(i-3,0),(i,1),(i+1,1),(i+5,0)) for i in [14,61,121,151,179])
    values = dict(blink=blink,happy=curve(t,(16,0),(36,.9),(49,.8),(64,0),(145,0),(165,.92),(185,0)),
                  surprised=curve(t,(65,0),(82,.95),(90,.82),(102,0)),
                  sad=curve(t,(92,0),(108,.78),(116,.6),(132,0)))
    for name,peak in zip(('aa','ih','ou','ee','oh','aa','ih'),(32,43,83,108,119,157,167)):
        values[name]=values.get(name,0)+curve(t,(peak-6,0),(peak,.63),(peak+7,0))
    custom={'happy':{'Fcl_BRW_Joy':.25,'Fcl_MTH_Up':.78},
            'surprised':{'Fcl_BRW_Surprised':.58,'Fcl_EYE_Surprised':.14,'Fcl_MTH_Surprised':.31}}
    for name,value in values.items():
        if name in custom:
            for channel,weight in custom[name].items():
                key=keys[channel]
                key.value=value*weight
                key.keyframe_insert(data_path='value',frame=t)
            continue
        for bind in presets[name]['morphTargetBinds']:
            key=keys[bind['index']+1]
            key.value=value*bind['weight']
            key.keyframe_insert(data_path='value',frame=t)

bones = {}
for name in ('head','neck','spine','chest','left_eye','right_eye','left_upper_arm','right_upper_arm'):
    bone=rig.pose.bones[getattr(human,name).node.bone_name]
    bone.rotation_mode='QUATERNION'
    bones[name]=(bone,rig.matrix_world.to_3x3() @ bone.bone.matrix_local.to_3x3())

def rotate(name,yaw=0,pitch=0,roll=0):
    bone,basis=bones[name]
    m=Matrix.Identity(3)
    for axis,angle in zip('ZXY',(yaw,pitch,roll)):
        m=m @ Matrix.Rotation(math.radians(angle),3,axis)
    bone.rotation_quaternion=(basis.inverted() @ m @ basis).to_quaternion()

animated={b.name:b for b,_ in bones.values()}
for chain in spring.springs:
    for j in list(chain.joints)[:-1]:
        animated[j.node.bone_name]=rig.pose.bones[j.node.bone_name]
spring.enable_animation=True
samples=[]
for step in range(-72,574):
    t=1+step/3
    yaw=curve(t,(13,0),(36,32),(45,31),(83,-32),(94,-31),(112,-19),(137,0))
    gaze=curve(t,(8,0),(14,6),(34,0),(43,0),(51,-6),(79,0),(110,0),(119,4),(133,0))
    tilt=curve(t,(24,0),(41,4),(60,0),(93,0),(111,-8),(135,0),(164,3),(184,0))
    nod=curve(t,(69,0),(84,-4),(100,0),(140,0),(150,12),(161,-2),(173,0))
    breath=.55*(1-math.cos(4*math.pi*(t-1)/192))
    for name,share in [('head',.60),('neck',.24),('chest',.11),('spine',.05)]:
        rotate(name,yaw*share,nod*share-(breath if name=='chest' else 0),tilt*share)
    for side in ('left','right'):
        rotate(side+'_eye',gaze)
        name=side+'_upper_arm'
        sign=1 if (rig.matrix_world @ bones[name][0].bone.head_local).x>0 else -1
        rotate(name,0,sign*yaw*.11,sign*(76-breath))
    bpy.context.view_layer.update()
    solver.update_pose_bone_rotations(bpy.context,1/72)
    if step>=0 and step%3==0:
        samples.append([b.rotation_quaternion.copy() for b in animated.values()])
spring.enable_animation=False
assert len(samples)==192
for i,sample in enumerate(samples):
    for b,q,start in zip(animated.values(),sample,samples[0]):
        if i>=180:
            q=q.slerp(start,curve(i,(180,0),(191,1)))
        b.rotation_quaternion=q
        b.keyframe_insert(data_path='rotation_quaternion',frame=i+1)
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'nagi-vroid-v02-alpha03-motion.blend'))
