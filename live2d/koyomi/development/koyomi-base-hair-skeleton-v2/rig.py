from design import *
from itertools import product
def frames(p):
    t=unit(np.diff(p,axis=-2))
    outward=(p[...,:-1,:]-center)/(radii**2)
    lift=unit(np.cross(t,outward))
    normal=np.cross(t,lift)
    return np.stack([lift,normal,t],-2)
def rotate(v,axis,deg):
    d=np.deg2rad(deg)[...,None]
    return v*np.cos(d)+np.cross(axis,v)*np.sin(d)+axis*(axis*v).sum(-1,keepdims=True)*(1-np.cos(d))
def pose(p,axes,q):
    # Apply distal rotations first, equivalent to accumulating parent matrices.
    r=np.broadcast_to(p,(*q.shape[:-2],9,3)).copy()
    for i in range(7,-1,-1):
        d=r[...,i+1:,:]-r[...,i:i+1,:]
        for j in [2,1,0]:
            d=rotate(d,axes[...,i:i+1,j,:],q[...,i:i+1,j])
        r[...,i+1:,:]=r[...,i:i+1,:]+d
    return r
def guard(shape,limits,q):
    p=A(shape['xyz']);f=A(shape['axes']);lim=A(limits)
    q=np.clip(A(q,dtype=float),lim[:,:,0],lim[:,:,1])
    if q.ndim!=3 or q.shape[1:]!=(8,3) or not np.isfinite(q).all():raise ValueError('expected N x 8 x 3 finite angles')
    trial=pose(p,f,q)
    bad=gap(trial)<1.01
    count=int(bad.sum())
    for _ in range(15):
        if not bad.any():break
        q[bad]*=.75
        trial[bad]=pose(p,f,q[bad])
        bad=gap(trial)<1.01
    if bad.any():raise ValueError('unsafe pose')
    return trial,q,count
def limits(k,p):
    # Direction-independent budget, reduced if any observed rest shape contacts the head.
    cap={'B':[7,11,8],'F':[4,7,5],'L':[8,12,9],'S':[5,8,6]}[k[0]]
    w=A([.12,.22,.35,.48,.63,.8,.92,1.])
    hi=np.floor(10*w[:,None]*cap)/10
    requested=np.stack([-hi,hi],-1)
    a=frames(p);out=requested.copy()
    for i,j in product(range(8),range(3)):
        v=p[:,None,i+1:,:]-p[:,None,i:i+1,:]
        test=np.arange(-int(round(hi[i,j]*10)),int(round(hi[i,j]*10))+1)/10
        pts=p[:,None,i:i+1,:]+rotate(v,a[:,None,i:i+1,j,:],test[:,None])
        vals=gap(np.concatenate([np.broadcast_to(p[:,None,i:i+1,:],pts[:,:,:1].shape),pts],axis=2)).min(0)
        for s in range(2):
            invalid=np.flatnonzero((vals<1.016)&(test*(2*s-1)>0))
            if len(invalid):
                out[i,j,s]=(2*s-1)*round(float(min(abs(test[invalid]))-.1),1)
    return out
def measure_range(paths):
    data={};axisrows=[['strand','node','axis','axis_x','axis_y','axis_z','min_deg','max_deg']]
    for k in ids:
        data[k]=limits(k,np.stack(list(paths[k].values())))
        f=frames(paths[k]['base'])
        for i,j in product(range(8),range(3)):
            axisrows.append([k,i,['lift','sway','twist'][j],*f[i,j].round(8),*data[k][i,j]])
    table('axes.csv',axisrows)
    return data
def build():
    p=rebuild();v=fit_views(p)
    rows=diagnostic(p,v)
    paths={k:{'base':p[k],**{a:v[k,a] for a in curves[k]}} for k in ids}
    lim=measure_range(paths)
    report=[['strand','angle','point','v1_px','base_px','view_px','base_z','view_z','camera_depth','observed_x','observed_y','projected_x','projected_y']]
    for k,a,i,e1,eb,e2 in rows:
        point=v[k,a][i];report.append([k,a,i,e1,round(eb,4),round(e2,4),round(p[k][i,2],4),round(point[2],4),round(camera(a)[2]@point,4),*curves[k][a]['line'][i],*proj(point,a).round(4)])
    table('projection.csv',report)
    data={'name':'小坂こよみ ヘアー骨格 v2','unit':'front pixel','coordinates':['character left','up','front'],'head':{'center':center.tolist(),'radii':radii.tolist()},
          'axisOrder':['lift','sway','twist'],'composition':'parent @ R_lift @ R_sway @ R_twist','cameras':cam,'locks':{}}
    for k,shapes in paths.items():
        data['locks'][k]=dict(color=pal[k],limits=lim[k].tolist(),rests={a:dict(xyz=points.round(7).tolist(),axes=frames(points).round(10).tolist(),lengths=norm(np.diff(points,axis=0)).round(7).tolist()) for a,points in shapes.items()})
    dump('hair.json',data)
    gltf(p,lim)
    return data
def gltf(p,lim):
    nodes=[dict(name='HairOrigin',children=[])]
    verts=[];colors=[]
    for k,line in p.items():
        parent=0;f=frames(line)
        for i,pt in enumerate(line):
            t=pt-line[i-1] if i else pt
            n=dict(name=f'{k}_{i:02}',translation=t.tolist())
            if i<8:
                n['extras']=dict(axes=f[i].tolist(),limits=lim[k][i].tolist())
                verts.extend([pt,line[i+1]]);colors.extend([[(v/255.)**2.2 for v in bytes.fromhex(pal[k][1:])]]*2)
            nodes[parent].setdefault('children',[]).append(len(nodes))
            parent=len(nodes);nodes.append(n)
    nodes.append({'name':'StaticLines','mesh':0})
    v=A(verts,dtype='<f4')
    blob=v.tobytes()+A(colors,dtype='<f4').tobytes()
    dump('hair.gltf',dict(asset={'version':'2.0'},nodes=nodes,scenes=[dict(nodes=[0,len(nodes)-1])],scene=0,
        meshes=[{'primitives':[{'mode':1,'attributes':{'POSITION':0,'COLOR_0':1},'material':0}]}],
        buffers=[dict(byteLength=len(blob),uri='data:application/octet-stream;base64,'+base64.b64encode(blob).decode())],
        bufferViews=[dict(buffer=0,byteOffset=i*v.nbytes,byteLength=v.nbytes,target=34962) for i in [0,1]],
        accessors=[dict(bufferView=i,componentType=5126,count=len(v),type='VEC3',**({'min':v.min(0).tolist(),'max':v.max(0).tolist()} if not i else {})) for i in [0,1]],
        materials=[{'extensions':{'KHR_materials_unlit':{}}}],extensionsUsed=['KHR_materials_unlit']))
if __name__=='__main__':build()
