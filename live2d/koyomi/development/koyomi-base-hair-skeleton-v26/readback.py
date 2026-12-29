from mix import *
from PIL import ImageDraw,ImageFont
import ctypes as c
# Both versions are evaluated read-only. No v25 coordinates enter the build.
lib=c.CDLL('/Applications/Live2D Cubism 5.3/res/libLive2DCubismCoreJNI.dylib')
P=c.c_void_p
I=c.c_int
F=c.c_float
def call(name,kind,*args):
    fun=getattr(lib,'csm'+name)
    fun.restype=kind
    return fun(*args)
def alloc(n):
    buf=c.create_string_buffer(n+64)
    return buf,P((c.addressof(buf)+63)&~63)
def run(v):
    path=Path('../koyomi-base-hair-skeleton-v25') if v==25 else Path('.')
    raw=(path/f'Hair{v}.moc3').read_bytes()
    a,x=alloc(len(raw));c.memmove(x,raw,len(raw))
    moc=P(call('ReviveMocInPlace',P,x,len(raw)));assert moc
    size=call('GetSizeofModel',I,moc)
    b,y=alloc(size)
    model=P(call('InitializeModelInPlace',P,moc,y,size));assert model
    def get(s,t):return call('Get'+s,c.POINTER(t),model)
    params=[r.decode() for r in get('ParameterIds',c.c_char_p)[:call('GetParameterCount',I,model)]]
    n=call('GetDrawableCount',I,model)
    values=get('ParameterValues',F)
    positions=get('DrawableVertexPositions',c.POINTER(F))
    sizes=get('DrawableVertexCounts',I)
    uvs=get('DrawableVertexUvs',c.POINTER(F))
    orders=get('RenderOrders',I)
    tex=Image.open(path/'texture_0.png').convert('RGBA')
    colors=[]
    for j in range(n):
        u,w=np.ctypeslib.as_array(uvs[j],shape=(sizes[j],2)).mean(0)
        colors.append(tex.getpixel((int(u*tex.width),int((1-w)*tex.height))))
    alpha=get('DrawableOpacities',F)
    start=np.cumsum([0]+sizes[:n],dtype='i')
    col=np.array(colors,'f')
    offsets=[np.ctypeslib.as_array(positions[j],shape=(sizes[j],2)) for j in range(n)]
    def frames(s):
        values[params.index('ParamHairMode')]=s
        for i in range(1441):
            values[params.index('ParamHairTurn')]=i/4
            call('UpdateModel',None,model)
            col[:,3]=alpha[:n]
            order=np.argsort(orders[:n]).astype('i')
            points=np.concatenate(offsets)*np.array([512,-512],'f')+512
            state=(start,points,col,order)
            if s==0 and i in (0,180,360,397,447,540,659,720,900,1080,1179,1260):
                Image.fromarray(raster(*state,w=512)).save(D/f'{v}_{i}.png')
            yield state
    for s in range(3):test(frames(s),f'mix{v}-{s}.csv')
run(int(sys.argv[1]))
