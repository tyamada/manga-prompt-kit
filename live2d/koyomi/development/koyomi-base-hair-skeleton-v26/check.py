from source8 import *
import ctypes as c, csv
from PIL import Image,ImageDraw
D=Path('scratch')
dll=c.CDLL('/Applications/Live2D Cubism 5.3/res/libLive2DCubismCoreJNI.dylib')
P=c.c_void_p
I=c.c_int
F=c.c_float
def call(name,kind,*args):
    fun=getattr(dll,'csm'+name)
    fun.restype=kind
    return fun(*args)
raw=Path('Hair26.moc3').read_bytes()
def alloc(n):
    buf=c.create_string_buffer(n+64)
    return buf,P((c.addressof(buf)+63)&~63)
a,x=alloc(len(raw))
c.memmove(x,raw,len(raw))
moc=P(call('ReviveMocInPlace',P,x,len(raw)))
assert moc
size=call('GetSizeofModel',I,moc)
b,y=alloc(size)
model=P(call('InitializeModelInPlace',P,moc,y,size))
assert model
def get(s,t):return call('Get'+s,c.POINTER(t),model)
def ids(s):
    return [v.decode() for v in get(s+'Ids',c.c_char_p)[:call('Get'+s+'Count',I,model)]]
params=ids('Parameter')
draw=ids('Drawable')
print(len(draw),params,flush=True)
values=get('ParameterValues',F)
positions=get('DrawableVertexPositions',c.POINTER(F))
sizes=get('DrawableVertexCounts',I)
uvs=get('DrawableVertexUvs',c.POINTER(F))
orders=get('RenderOrders',I)
idx=get('DrawableIndices',c.POINTER(c.c_ushort))
counts=get('DrawableIndexCounts',I)
tex=Image.open('texture_0.png').convert('RGBA')
spec={line.split()[0]:line.split()[1] for line in (D/'spec.tsv').read_text().splitlines()}
assert set(draw)==set(spec)
colors=[]
for j,n in enumerate(draw):
    u,v=np.ctypeslib.as_array(uvs[j],shape=(sizes[j],2)).mean(0)
    color=tex.getpixel((int(u*tex.width),int((1-v)*tex.height)))
    assert bytes(color[:3]).hex()==spec[n][1:].lower() and color[3]==255
    colors.append(color)
    if j<3:print(n,u,v,color,spec[n])
alpha=get('DrawableOpacities',F)
def render():
    im=Image.new('RGB',(1024,1024),'#f5f6fc')
    d=ImageDraw.Draw(im)
    for j in np.argsort(orders[:len(draw)]):
        if alpha[j]<=0:continue
        back=im.copy() if alpha[j]<1 else None
        points=np.ctypeslib.as_array(positions[j],shape=(sizes[j],2))*[512,-512]+512
        for tri in np.ctypeslib.as_array(idx[j],shape=(counts[j],)).reshape(-1,3):
            d.polygon([tuple(p) for p in points[tri]],colors[j])
        if back is not None:im.paste(Image.blend(back,im,alpha[j]))
    return im
pic=Image.new('RGB',(1024,512))
bands=[draw.index(n+'Strip') for n in names]
alternates=[draw.index(n+"StripAlt") for n in names]
result=[]
with open('core.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['mode','deg','link3d','axis2d','rail2d'])
    for s in range(3):
        z=np.load(D/f'pose{s}.npz')
        q,L,m,h=[z[k] for k in ['q','L','m','h']]
        np.savez_compressed(['Turn','ShoulderCycle','ShoulderRaised'][s]+'.npz',local=q,rotation=m,length=L,locks=names)
        expected=transform(m,h)[...,:2]
        data=[]
        refs=json.loads(Path('Hair26.model3.json').read_text())['FileReferences']
        motion=json.loads(Path(list(refs['Motions'].values())[s][0]['File']).read_text())
        tracks={params.index(t['Id']):t['Segments'] for t in motion['Curves']}
        assert motion['Meta']['Duration']==6 and all(a[2]==0 and a[3]==6 for a in tracks.values())
        for i in range(1441):
            for j,a1 in tracks.items():values[j]=a1[1]+(a1[4]-a1[1])*i/1440
            call('UpdateModel',None,model)
            if not s and i%180==0 and i<1440:pic.paste(render().resize((256,256),Image.Resampling.LANCZOS),(i//180%4*256,i//720*256))
            a2=np.array([np.ctypeslib.as_array(positions[j],shape=(35,3,2))[2:] for j in bands])
            assert all(np.array_equal(pt,np.ctypeslib.as_array(positions[j],shape=(35,3,2))[2:]) for pt,j in zip(a2,alternates))
            data.append(a2*256+[0,-59])
        data=np.array(data)
        print(data[0,0,0],expected[0,0,0],flush=True)
        v=data[:-1]
        diff=norm(v-expected)
        length=np.abs(norm(np.diff(q,axis=2))-L)
        err=norm(v[:,:,::4,1]-transform(m,q)[...,:2])
        for i in range(1440):writer.writerow([s,i/4,length[i].max(),err[i].max(),diff[i].max()])
        def smoothness(vec):
            delta=vec[::2]-np.roll(vec[::2],1,0)
            return [float(norm(delta).max()),float(norm(delta-np.roll(delta,1,0)).max())]
        r=dict(mode=s,length=length.max(),keyAxis=err[::2].max(),midAxis=err[1::2].max(),keyRails=diff[::2].max(),midRails=diff[1::2].max(),loop=norm(data[0]-data[-1]).max(),local3D=smoothness(q),screen2D=smoothness(v[:,:,::4,1]),expected2D=smoothness(expected[:,:,::4,1]))
        if not s:
            r['art']=norm((v[::180,:,::4,1]-uv)[visible]).max()
            pic.save('core.png')
        print(r,flush=True)
        result.append(r)
Path('core.json').write_text(json.dumps(dict(drawables=len(draw),core=call('GetVersion',I),results=result),indent=2)+'\n')
assert max(r['keyRails'] for r in result)<.001 and result[0]['art']<.001
