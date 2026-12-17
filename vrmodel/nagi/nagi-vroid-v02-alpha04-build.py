"""Blender 5.3. Run on v02-alpha03-motion.blend. Bake garment-aware secondary motion."""
from pathlib import Path
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3-2*t)
def coords(data):
    p=np.empty(len(data)*3,dtype=np.float32)
    data.foreach_get('co',p)
    return p.reshape(-1,3).astype(float)
def write(data,p):
    data.foreach_set('co',np.ascontiguousarray(p,dtype=np.float32).ravel())
def eyes():
    face=bpy.data.objects['Face']
    for key in face.data.shape_keys.key_blocks:
        p=coords(key.data)*1000
        x,y,z=p.T
        a=abs(x)
        h=z-1525
        w=smooth(a,5,19)*smooth(a,91,73)*smooth(-y,21,39)*smooth(h,-32,-14)*smooth(h,26,13)
        outer=smooth(a,44,73)
        inner=smooth(a,37,19)
        p[:,2]+=w*(3.6*outer-1.2*inner+1.4*smooth(h,-6,-13)-.65*smooth(h,2,9))
        p[:,0]+=w*np.sign(x)*(2.6*outer-2.4*inner)
        write(key.data,p*.001)
    write(face.data.vertices,coords(face.data.shape_keys.key_blocks[0].data))
    for m in face.data.materials:
        if 'FaceEyeline' in m.name or 'FaceEyelash' in m.name:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and n.image.size[0]>128:
                    im=n.image
                    if im.get('inked'):continue
                    print('ink',im.name)
                    a=np.empty(len(im.pixels),np.float32)
                    im.pixels.foreach_get(a)
                    rgba=a.reshape(-1,4)
                    rgba[:,:3]*=[.12,.16,.28]
                    rgba[:,3]=1-(1-rgba[:,3])**1.45
                    im.pixels.foreach_set(a)
                    im.update()
                    im.pack()
                    im['inked']=True
def transform(b):
    bone=rig.pose.bones['J_Bip_C_'+b]
    return np.array(rig.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()@rig.matrix_world.inverted())
def apply(m,p):
    return p@m[:3,:3].T+m[:3,3]
def blend(a,b,w):
    return a+(b-a)*w[:,None]
def surface():
    ob=bpy.data.objects['Body'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ob.data
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in mesh.vertices],
        [t.vertices[:] for t in mesh.loop_triangles if any(k in mesh.materials[t.material_index].name for k in ('_Tops_','_Tie_','_Bottoms_'))],all_triangles=True)
def bake(ob,p,samples):
    # World-space cache in a compact orthogonal shape basis, leaving the rig intact.
    ob.modifiers['Armature'].show_viewport=False
    ob.modifiers['Armature'].show_render=False
    ob.shape_key_add(name='Basis',from_mix=False)
    a=(np.asarray(samples)-p).reshape(192,-1)
    d,u=np.linalg.eigh(a@a.T)
    count=0
    for j in range(191,-1,-1):
        if d[j]<1e-12:break
        w=u[:,j]/abs(u[:,j]).max()
        v=(w@a)/(w@w)
        if np.max(abs(v))<.000012:continue
        k=ob.shape_key_add(name=f'Follow {count:02}',from_mix=False)
        write(k.data,p+v.reshape(-1,3))
        k.slider_min=-1
        for f,value in enumerate(w,1):
            k.value=float(value)
            k.keyframe_insert(data_path='value',frame=f)
        count+=1
    print(ob.name,count,flush=True)
eyes()
parts={}
for n in ['Locks.L','Locks.R','Back']:
    ob=bpy.data.objects['Nagi.Hair.'+n]
    parts[n]=(ob,coords(ob.data.vertices),[])
history=[]
for f in range(1,193):
    s.frame_set(f)
    head,chest,hips=map(transform,['Head','UpperChest','Hips'])
    history.append(head)
    lag=history[max(0,f-5)]
    body=surface()
    for name,(ob,p,out) in parts.items():
        z=p[:,2]
        h=apply(head,p)
        c=apply(chest,p)
        delayed=apply(lag,p)
        if name=='Back':
            base=blend(apply(hips,p),c,smooth(z,1.,1.34))
            q=blend(base,h,smooth(z,1.24,1.54))
            q[:,0]+=(delayed[:,0]-p[:,0])*.20*smooth(z,1.46,.94)
            q[:,1]+=.018*smooth(z,1.46,1.21)
        else:
            q=blend(c,h,smooth(z,1.375,1.525))
            q[:,0]+=(delayed[:,0]-c[:,0])*.115*smooth(z,1.49,1.34)
            # Keep outer strands inside the sleeve seam and clear of the bow.
            lateral=p[:,0]
            inset=np.maximum(0.,abs(lateral)-.091)*.55*smooth(z,1.425,1.31)
            q-=np.outer(np.sign(lateral)*inset,chest[:3,0])
            # Damp normal motion against the moving blouse, retaining strand depth.
            for i in np.flatnonzero(z<1.415):
                x,y,height=q[i]
                v=body.ray_cast((x,-.5,height),(0,1,0))[0]
                if v is None:continue
                d=v.y-y
                target=.0075+.003*np.tanh((d-.017)/.015)
                a=min(1.,max(0.,(1.39-z[i])/.068))
                q[i,1]=min(y+.042,v.y-max(.0045,d+(target-d)*a*a*(3-2*a)))
        out.append(q)
    if f%32==0:print(f,flush=True)
for ob,p,out in parts.values():bake(ob,p,out)
s.frame_set(1)
s.render.filepath='//front/nagi-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'nagi-vroid-v02-alpha04-motion.blend'))
