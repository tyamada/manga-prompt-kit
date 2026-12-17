"""Create new actions from the alpha44 scene. Run in Blender 5.3 with VRM Add-on enabled."""
import bpy,math,sys,json,importlib,numpy as np
from mathutils import Matrix
from pathlib import Path
here=Path(__file__).resolve().parent
tmp=Path(sys.argv[-1]).resolve()
scene=bpy.context.scene
rig=next(x for x in scene.objects if x.type=='ARMATURE')
face=bpy.data.objects['Face']
keys=face.data.shape_keys
ext=rig.data.vrm_addon_extension
spring=ext.spring_bone1
solver=importlib.import_module(type(ext).__module__.split('.editor.')[0]+'.editor.spring_bone1.handler')
spring.enable_animation=False
scene.frame_set(1)
rig.animation_data_clear()
keys.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
for k in keys.key_blocks:k.value=0
scene.frame_start,scene.frame_end,scene.render.fps=1,97,30
scene.render.fps_base=1
scene.timeline_markers.clear()
for f,name in [(1,'正面'),(25,'画面左'),(49,'正面通過'),(73,'画面右'),(97,'正面')]:scene.timeline_markers.new(name,frame=f)
scene.camera=bpy.data.objects['front']
scene.camera.location.z=1.501
scene.camera.data.ortho_scale=.381
scene.render.resolution_x=scene.render.resolution_y=600
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=4
scene.render.filepath='//frames/'
bones={}
for name in ('head','neck','spine','chest','left_eye','right_eye','left_upper_arm','right_upper_arm'):
 b=rig.pose.bones[getattr(ext.vrm1.humanoid.human_bones,name).node.bone_name]
 b.rotation_mode='QUATERNION'
 bones[name]=(b,rig.matrix_world.to_3x3() @ b.bone.matrix_local.to_3x3())
def turn(name,yaw=0,pitch=0,roll=0):
 b,basis=bones[name]
 m=Matrix.Identity(3)
 for axis,angle in zip('ZXY',(yaw,pitch,roll)):m=m @ Matrix.Rotation(math.radians(angle),3,axis)
 b.rotation_quaternion=(basis.inverted() @ m @ basis).to_quaternion()
animated={b.name:b for b,_ in bones.values()}
for chain in spring.springs:
 for joint in list(chain.joints)[:-1]:animated[joint.node.bone_name]=rig.pose.bones[joint.node.bone_name]
def pose(yaw,gaze=0,vertical=0):
 for name,share in [('head',.60),('neck',.24),('chest',.11),('spine',.05)]:turn(name,yaw*share)
 for side in ('left','right'):
  turn(side+'_eye',gaze,-vertical)
  name=side+'_upper_arm'
  sign=1 if (rig.matrix_world @ bones[name][0].bone.head_local).x>0 else -1
  turn(name,0,sign*yaw*.11,sign*76)
 bpy.context.view_layer.update()
def sample(file,key,start):
 m=json.loads((here.parents[1]/'runtime/motions'/(file+'.motion3.json')).read_text(encoding='utf8'))
 s=next(c['Segments'] for c in m['Curves'] if c['Id']=='Param'+key)
 assert np.allclose(s[::3][start:start+97],(np.arange(97)+start)/30)
 return np.array(s[1::3][start:start+97])
def seq(key):return sample('ContinuityCheck',key,398)
yaw=sample('TurnCheck','AngleX',0)
assert np.allclose(yaw,seq('AngleX'),atol=1e-5)
assert np.allclose(seq('EyeLOpen'),seq('EyeROpen'))
iris=list({j for p in face.data.polygons if p.material_index==1 for j in p.vertices})
def point(i):
 f=face.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return f.matrix_world@f.data.vertices[i].co
pose(0)
eyes=np.array([point(i).x for i in iris])
scale=86/(eyes.max()+eyes[eyes>0].min())
x0=point(3213).x
def target(mm):
 lo,hi=-55,55
 for _ in range(15):
  a=(lo+hi)/2;pose(a)
  if (point(3213).x-x0)*scale<mm:lo=a
  else:hi=a
 return a
left,right=target(-74),target(77)
print('angles',left,right,'scale',scale,flush=True)
fit=yaw*np.where(yaw<0,left/yaw.min(),right/yaw.max())
blink=1-seq('EyeLOpen')
gx=seq('EyeBallX')*10
gy=seq('EyeBallY')*10
for mode,angles in [('matched',fit),('continuity',yaw),('turn',yaw)]:
 rig.animation_data_clear();keys.animation_data_clear()
 for b in animated.values():b.matrix_basis=Matrix.Identity(4)
 spring.enable_animation=True
 samples=[]
 for step in range(-90,289):
  t=max(0,step/3)
  def at(a):return float(np.interp(t,np.arange(97),a))
  pose(at(angles),at(gx) if mode!='turn' else 0,at(gy) if mode!='turn' else 0)
  solver.update_pose_bone_rotations(bpy.context,1/90)
  if step>=0 and step%3==0:samples.append([b.rotation_quaternion.copy() for b in animated.values()])
 spring.enable_animation=False
 assert len(samples)==97
 for n,sample in enumerate(samples):
  for b,q in zip(animated.values(),sample):
   if n:q.make_compatible(b.rotation_quaternion)
   b.rotation_quaternion=q
   b.keyframe_insert(data_path='rotation_quaternion',frame=n+1)
  k=keys.key_blocks[14]
  k.value=float(blink[n]) if mode!='turn' else 0
  k.keyframe_insert(data_path='value',frame=n+1)
 for obj,label in [(rig,'Rig'),(keys,'Face')]:
  act=obj.animation_data.action;act.name='Nagi183-'+mode+'-'+label;act.use_fake_user=True
 print(mode,keys.key_blocks[14].name,flush=True)
scene.frame_set(1)
for obj,label in [(rig,'Rig'),(keys,'Face')]:
 obj.animation_data.action=bpy.data.actions['Nagi183-matched-'+label]
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(tmp/'Nagi-alpha44-v183.blend'),compress=True)
bpy.data.libraries.write(str(here/'Nagi183-actions.blend'),{act for act in bpy.data.actions if act.name.startswith('Nagi183-')},fake_user=True,compress=True)
(tmp/'motion.json').write_text(json.dumps(dict(scale=scale,turn=yaw.tolist(),continuity=yaw.tolist(),matched=fit.tolist(),blink=blink.tolist(),gx=gx.tolist(),gy=gy.tolist())),encoding='utf8')
