from measure import *
from math import sin,cos,radians
import base64
def camera(k):
    a=radians(int(k))
    return A([[cos(a),0,-sin(a)],[0,-1,0]])
def origin(cam):return A([cam['cx'],cam['top']+115])
def fit(key,views,cam):
    out=[]
    for i in range(9):
        X=[];Y=[];W=[]
        for k,obs in views.items():
            X.extend(camera(k))
            Y.extend(A(obs['line'][i])-origin(cam[k]))
            strength=1 if obs['solo'][i] else .45
            if k in ['000','180']:strength*=3
            if key.startswith('B') and k not in ['000','180']:strength*=.6
            W.extend([strength,strength])
        X,Y,W=map(A,(X,Y,W))
        w=W
        for _ in range(12):
            p=np.linalg.solve(X.T@(w[:,None]*X),X.T@(w*Y))
            w=W/np.maximum(1,abs(X@p-Y)/15)
        out.append(p)
    return A(out)

def fair(x):
    D=np.diff(np.eye(9),2,axis=0)
    return np.linalg.solve(np.eye(9)+.23*D.T@D,x)
# A new approximate head envelope fitted to the unrigged sheets.
radii=A([94.,119.,107.])
center3=A([0.,-4.,0.])
def project_out(x):
    # Support each edge of the normalized polyline by a tangent plane.
    z=(x-center3)/radii
    for _ in range(20):
        for i in range(8):
            a,b=z[i:i+2];v=b-a
            q=a-v*np.clip(a@v/(v@v),-1,0)
            length=np.linalg.norm(q)
            if length<1.012:z[i:i+2]+=q*(1.012/length-1)
    return center3+z*radii
def arrange(curves):
    for key,path in curves.items():
        if key.startswith('B'):
            j=int(key[1])
            # Inner rear locks pass behind the head, not in front of its centre.
            limit=[33,65,93,112,112,93,65,33][j-1]
            path[:,2]=np.minimum(path[:,2],np.interp(np.arange(9),[0,1,3,5,8],[12,-.45*limit,-limit,-limit,-.53*limit]))
        if key.startswith('S'):path[:,2]=np.maximum(path[:,2],[39,43,42,42,43,46,49,51,50])
        if key.startswith('F'):path[:,2]=np.maximum(path[:,2],42)
        curves[key]=fair(path)
    for key in ['SR1','SR2','LR1','LR2','B1','B2','B3','B4']:
        other='B'+str(9-int(key[1])) if key[0]=='B' else key[0]+'L'+key[2]
        a,b=curves[key],curves[other]
        reflect=A([-1,1,1])
        shared=(a+reflect*b)*.5
        curves[key]=.25*a+.75*shared
        curves[other]=.25*b+.75*reflect*shared
    return {k:project_out(v) for k,v in curves.items()}
def clearance(path):
    z=(path-center3)/radii;seg=np.diff(z,axis=0)
    t=np.clip(-np.sum(z[:-1]*seg,1)/np.sum(seg**2,1),0,1)
    return np.min(np.linalg.norm(z[:-1]+t[:,None]*seg,axis=1))

def export_gltf(model):
    joints=list(model['nodes'])
    gltf_nodes=[{'name':k,'translation':v['local'],'children':[i for i,j in enumerate(joints) if model['nodes'][j]['parent']==k]} for k,v in model['nodes'].items()]
    for n in gltf_nodes:
        if not n['children']:del n['children']
    # Unskinned guide hierarchy and a rest-only line preview, in head pixels.
    vert=[];colors=[]
    for key,c in model['chains'].items():
        rgb=bytes.fromhex(pal[key][1:])
        for a,b in zip(c,c[1:]):
            for j in [a,b]:
                vert.append(model['nodes'][j]['xyz'])
                colors.append([(v/255)**2.2 for v in rgb])
    v=A(vert,dtype='<f4');data=v.tobytes()+A(colors,dtype='<f4').tobytes()
    gltf_nodes.append({'name':'RestPreview','mesh':0})
    save('hair.gltf',{'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0,len(joints)]}],
        'nodes':gltf_nodes,'buffers':[{'byteLength':len(data),'uri':'data:application/octet-stream;base64,'+base64.b64encode(data).decode()}],
        'bufferViews':[{'buffer':0,'byteOffset':j*v.nbytes,'byteLength':v.nbytes,'target':34962} for j in range(2)],
        'accessors':[{'bufferView':j,'componentType':5126,'count':len(v),'type':'VEC3',**({'min':v.min(0).tolist(),'max':v.max(0).tolist()} if j==0 else {})} for j in range(2)],
        'materials':[{'extensions':{'KHR_materials_unlit':{}}}],'extensionsUsed':['KHR_materials_unlit'],
        'meshes':[{'primitives':[{'mode':1,'attributes':{'POSITION':0,'COLOR_0':1},'material':0}]}]})
def build():
    obs,cameras=measure()
    curves=arrange({key:fit(key,v,cameras) for key,v in obs.items()})
    nodes={'HairOrigin':dict(parent=None,local=[0,0,0],xyz=[0,0,0],role='anchor')}
    chains={};corrections={};measurements=[['id','color','views','length_px','root_x','root_y','root_z','tip_x','tip_y','tip_z','min_normalized_radius']]
    checks=[['angle','id','point','solo_color','full_color','art_x','art_y','projection_x','projection_y','error_px','dx','dy']]
    for key,line in curves.items():
        assert clearance(line)>1.0119
        chains[key]=[];corrections[key]={}
        for i,p in enumerate(line):
            name=f'{key}_{i:02}'
            parent='HairOrigin' if not i else chains[key][-1]
            local=p-A(nodes[parent]['xyz'])
            nodes[name]=dict(parent=parent,local=local.round(6).tolist(),xyz=p.round(6).tolist(),
                             role='root' if not i else 'tip' if i==8 else 'guide',length=float(np.linalg.norm(local)) if i else None)
            chains[key].append(name)
        measurements.append([key,pal[key],len(obs[key]),round(np.linalg.norm(np.diff(line,axis=0),axis=1).sum(),3),*line[0].round(3),*line[-1].round(3),round(clearance(line),5)])
        for k,s in obs[key].items():
            pixels=line@camera(k).T+origin(cameras[k]);delta=A(s['line'])-pixels
            corrections[key][k]=delta.round(4).tolist()
            for i,(xy,d) in enumerate(zip(pixels,delta)):
                checks.append([k,key,i,int(s['solo'][i]),int(s['full'][i]),*s['line'][i],*xy.round(3),round(np.linalg.norm(d),3),*d.round(3)])
    model=dict(name='小坂こよみ ヘアー骨格 v1',unit='reference pixel',axes=['left','up','front'],palette=pal,
               head=dict(center=center3.tolist(),radii=radii.tolist()),cameras=cameras,nodes=nodes,chains=chains,screenOffsets=corrections)
    save('hair.json',model);export_gltf(model)
    table('lengths.csv',measurements);table('projection.csv',checks)
    for group in ['F','S','L','B','']:
        rows=[r for r in checks[1:] if r[1].startswith(group)]
        vals=A([r[-3] for r in rows])
        print(group,len(vals),np.percentile(vals,[50,90,100]).round(1),max(rows,key=lambda r:r[-3]))
if __name__=='__main__':build()
