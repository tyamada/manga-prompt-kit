"""Bake a tapered follow-through on alpha44's two temple locks in Blender."""
from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parent
s = bpy.context.scene
hair = bpy.data.objects['Hair']
rig = hair.modifiers[0].object
assert not hair.data.shape_keys and not hair.modifiers[0].use_deform_preserve_volume
ids = sorted({i for p in hair.data.polygons
              if 'Front locks' in hair.data.materials[p.material_index].name for i in p.vertices})
assert ids == list(range(24794,25520))
rings = np.array(ids).reshape(2,33,11)
bones = [rig.pose.bones[f'Nagi_FrontLock_{side}_{i}'] for side in 'RL' for i in range(1,5)]
weights = np.zeros((726,8))
for i,idx in enumerate(ids):
    for g in hair.data.vertices[idx].groups:
        if g.weight:
            weights[i,[b.name for b in bones].index(hair.vertex_groups[g.group].name)] = g.weight
weights /= weights.sum(axis=1,keepdims=True)
positions, matrices = [], []
for t in range(1,193):
    s.frame_set(t)
    obj = hair.evaluated_get(bpy.context.evaluated_depsgraph_get())
    positions.append(np.array([obj.data.vertices[i].co for i in ids]).reshape(2,33,11,3).mean(2))
    transforms = [np.array((b.matrix @ b.bone.matrix_local.inverted()).to_3x3()) for b in bones]
    matrices.append((weights @ np.reshape(transforms,(8,9))).reshape(-1,3,3))
pos = np.array(positions)
delta = pos-pos[0]
offset = np.zeros_like(pos)
def ease(x):
    x = np.clip(x,0,1)
    return x*x*(3-2*x)

# Keep the scalp attachment. Down the strand, follow a delayed, smaller
# fraction of the cheek's lateral travel and settle toward the chest plane.
frames = np.arange(192)
for side in range(2):
    for i in range(7,33):
        u = (i-6)/26
        delay = 3.6*u
        follow = np.interp(frames-delay,frames,delta[:,side,6,0])
        x = follow*(1-.81*u)
        offset[:,side,i,0] = (x-delta[:,side,i,0])*ease((i-6)/4)
        depth = delta[:,side,i,1]
        offset[:,side,i,1] = (-.92*depth-.009*np.abs(follow)/.05)*ease((i-7)/10)
offset *= (1-ease((frames-180)/11))[:,None,None,None]

# Invert linear skinning for each section. Store the correction as a small
# set of animated relative shape keys instead of 192 copies of Hair.
world = np.repeat(offset[:,:, :,None,:],11,axis=3).reshape(192,726,3)
local = np.linalg.solve(np.array(matrices),world[...,None])[...,0]
flat = local.reshape(192,-1)
U,D,V = np.linalg.svd(flat,full_matrices=False)
basis = hair.shape_key_add(name='Basis',from_mix=False)
rest = np.array([basis.data[i].co for i in ids])
for k,d in enumerate(D):
    if d < 1e-5:
        break
    peak = max(abs(U[:,k]))
    key = hair.shape_key_add(name=f'Lock flow {k+1:02}',from_mix=False)
    key.slider_min = -1
    for idx,point in zip(ids,rest+(V[k]*d*peak).reshape(-1,3)):
        key.data[idx].co = point
    for t,val in enumerate(U[:,k]/peak,1):
        key.value = val
        key.keyframe_insert(data_path='value',frame=t)
print('modes',len(hair.data.shape_keys.key_blocks)-1)
s.frame_set(1)
s.camera.location.z=1.41
s.camera.data.ortho_scale=.60
s.render.filepath = '//wide45/nagi-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'nagi-vroid-v01-alpha45-motion.blend'))
