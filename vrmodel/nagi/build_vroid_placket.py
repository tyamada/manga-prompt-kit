"""Nagi alpha34: blouse folds, placket and four skinned pearl buttons."""
from pathlib import Path
import sys
import tempfile
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_vroid_uniform import encode_png
from build_vroid_rear_hair import read_vrm, write_vrm, smooth

SHA="f0ddb7b3d9d407962918b9d69ba7622da588a1817a2922d53af6aa77e24730a8"
HEIGHTS=(1338,1278,1216,1157)


def panel(x,y,z):
    # Curves in millimetres on the shirt, independent of UV compression at the waist.
    r=abs(x)
    t=np.clip((1269-y)/116,0,1)
    path=29+22*t+29*t*t+np.sign(x)*1.5*t
    flank=path+(1-t)*(72+11*np.sign(x))
    crown=1134+13*np.exp(-((r-42)/21)**2)+.052*r+15*smooth(r,72,112)
    return r,t,path,flank,crown


def drape(p):
    x,y,z=p.T
    r,t,path,flank,crown=panel(x,y,z)
    front=smooth(z,23,71)*smooth(y,1126,1146)*(1-smooth(y,1250,1280))
    dz=(-4*np.exp(-((r-path)/12)**2)+2*np.exp(-((r-path+17)/14)**2))*front
    dz-=2.5*np.exp(-((y-crown)/7)**2)*smooth(z,35,73)*smooth(r,10,26)
    return np.column_stack((x,y,z+dz))


def fabric(p):
    x,y,z=p.T
    r,t,path,flank,crown=panel(x,y,z)
    # A tapered shadow on each side of the torso, with a narrower return fold.
    def stroke(distance,width):
        return 1-smooth(abs(distance)-width,-.4,.65)
    taper=np.sin(np.pi*t)**.78
    valley=stroke(r-path,3.9*taper)*smooth(t,0,.055)*(1-smooth(t,.95,1))
    turn=stroke(r-flank,5.8*np.minimum(1,taper*2.5))*smooth(t,.30,.67)*(1-smooth(t,.96,1))
    low=1-smooth(y-crown,-1,1)
    edge=stroke(y-crown,.76)*smooth(r,12,25)*(1-smooth(r,60,74))
    seam=stroke(r-11,.54)
    placket=1-smooth(r,10,11)
    shadow=np.maximum(valley,turn)*smooth(r,24,32)
    shade=shadow*.76+low*.75+.74*edge+.33*np.exp(-((r-13)/2)**2)
    shade+=1.49*seam+.45*stroke(r-path+3,.55)*taper
    shade+=.32*np.exp(-((r-97)/16)**2)*smooth(t,0,.65)
    tone=np.array([221,214,232])-shade[:,None]*[48,48,38]
    tone+=(placket*4+stroke(r-9.5,.58)*9)[:,None]
    for height in HEIGHTS:
        tone-=np.exp(-((x-.8)**2+(y-height+1.3)**2)/23)[:,None]*[52,50,42]
    return tone


def paint(pixels,tri,uv,pts):
    h,w=pixels.shape[:2]
    for face in tri:
        if not (np.min(face)>=4567 and np.max(face)<5284):continue
        xyz=pts[face]
        if max(xyz[:,2])<5 or min(xyz[:,1])>1380:continue
        a,b,c=uv[face]*[w,h]-.5
        left,top=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        right,bottom=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        yy,xx=np.mgrid[top:bottom+1,left:right+1]
        weights=(np.stack((xx,yy),axis=-1)-a)@np.linalg.inv(np.stack((b-a,c-a)))
        mask=(weights.min(axis=2)>=-1e-5)&(weights.sum(axis=2)<=1.00001)
        u,v=weights[mask].T
        p=xyz[0]+u[:,None]*(xyz[1]-xyz[0])+v[:,None]*(xyz[2]-xyz[0])
        mix=smooth(p[:,2],12,50)*(1-smooth(p[:,1],1354,1374))
        rows,cols=yy[mask],xx[mask]
        src=pixels[rows,cols,:3]
        pixels[rows,cols,:3]=src+mix[:,None]*(fabric(p)-src)
    # Dedicated UV island below the blouse pattern.
    yy,xx=np.mgrid[:h,:w]
    region=(abs(xx/w-.5)<.069)&(abs(yy/h-.82)<.069)
    x=(xx[region]/w-.5)/.06
    y=(yy[region]/h-.82)/.06
    radius=np.hypot(x,y)
    shade=105*smooth(radius,.84,.94)+25*np.exp(-((radius-.56)/.09)**2)+12*y
    for u in (-.17,.17):
        shade+=104*(1-smooth(np.hypot(x-u,y),.055,.114))
    pixels[region,:3]=np.array([246,241,252])-shade[:,None]
    pixels[region,3]=255


def buttons(attrs):
    p=attrs['POSITION']*1000
    ids=np.arange(4567,5284)
    ids=ids[(abs(p[ids,0])<.2)&(p[ids,2]>30)]
    ids=ids[np.argsort(p[ids,1])]
    levels=p[ids,1]
    extra={k:[] for k in attrs}
    faces=[]
    count=28
    for h in HEIGHTS:
        j=np.searchsorted(levels,h)
        i0,i1=ids[j-1:j+1]
        slope=(p[i1,2]-p[i0,2])/(p[i1,1]-p[i0,1])
        center=np.array([0,h,np.interp(h,levels,p[ids,2])])
        up=np.array([0,1,slope])/np.hypot(1,slope)
        front=np.cross([1,0,0],up)
        bone=i0 if h-levels[j-1]<levels[j]-h else i1
        start=len(p)+len(extra['POSITION'])
        # Radial profile from shallow centre to rolled rim, then into the fabric.
        for ring,(radius,depth,tilt) in enumerate(((0,1.24,0),(2.75,1.26,-.12),(3.7,1.67,0),(4.38,1.31,.75),(4.55,.70,1.45),(4.28,-1.1,1.7))):
            for k in range(count if ring else 1):
                a=2*np.pi*k/count
                u,v=np.cos(a),np.sin(a)
                radial=np.array([u,0,0])+v*up
                extra['POSITION'].append((center+radius*radial+depth*front)/1000)
                extra['NORMAL'].append(np.cos(tilt)*front+np.sin(tilt)*radial)
                extra['TEXCOORD_0'].append([.5+.06*u*radius/4.55,.82-.06*v*radius/4.55])
                for key in ('JOINTS_0','WEIGHTS_0'):extra[key].append(attrs[key][bone])
                if ring:
                    a0=start+1+(ring-1)*count
                    i=a0+k
                    j=a0+(k+1)%count
                    if ring==1:faces.append((start,i,j))
                    else:faces.extend(((i-count,i,j),(i-count,j,j-count)))
    return extra,np.array(faces,dtype='<u4')


def build(source,target):
    doc,raw=read_vrm(source,SHA)
    doc['extensions']['VRMC_vrm']['meta']['version']='v01-alpha34'
    top=next(p for m in doc['meshes'] for p in m['primitives'] if p['material']==8)
    def read(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        cols={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        assert v.get('byteStride',np.dtype(dtype).itemsize*cols)==np.dtype(dtype).itemsize*cols
        return np.frombuffer(raw,dtype,count=a['count']*cols,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).copy().reshape(-1,cols)
    def append(view,data):
        raw.extend(bytes(-len(raw)%4))
        view.update(byteOffset=len(raw),byteLength=len(data))
        raw.extend(data)
    def replace(index,values):
        a=doc['accessors'][index]
        a.update(count=len(values),byteOffset=0)
        if 'min' in a:a.update(min=values.min(0).tolist(),max=values.max(0).tolist())
        append(doc['bufferViews'][a['bufferView']],values.tobytes())
    attrs={k:read(i) for k,i in top['attributes'].items()}
    tri=read(top['indices']).reshape(-1,3)
    ids=np.arange(4567,5284)
    pts=attrs['POSITION'][ids].astype(float)*1000
    attrs['POSITION'][ids]=drape(pts)/1000
    jac=np.stack([(drape(pts+d)-drape(pts-d))/.02 for d in np.eye(3)*.01],axis=2)
    n=np.linalg.solve(jac.transpose(0,2,1),attrs['NORMAL'][ids,:,None])[...,0]
    attrs['NORMAL'][ids]=n/np.linalg.norm(n,axis=1)[:,None]
    extra,faces=buttons(attrs)
    for k,i in top['attributes'].items():
        replace(i,np.vstack((attrs[k],np.array(extra[k],dtype=attrs[k].dtype))))
    replace(top['indices'],np.vstack((tri,faces)).reshape(-1,1))
    tex=doc['materials'][8]['pbrMetallicRoughness']['baseColorTexture']['index']
    view=doc['bufferViews'][doc['images'][doc['textures'][tex]['source']]['bufferView']]
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp,'fabric.png')
        start=view['byteOffset']
        path.write_bytes(raw[start:start+view['byteLength']])
        image=bpy.data.images.load(str(path))
        image.colorspace_settings.name='Non-Color'
        w,h=image.size
        buf=np.empty(w*h*4,dtype=np.float32)
        image.pixels.foreach_get(buf)
        bpy.data.images.remove(image)
        rgba=buf.reshape(h,w,4)[::-1].copy()*255
        paint(rgba,tri,attrs['TEXCOORD_0'],attrs['POSITION']*1000)
        assert np.isfinite(rgba).all()
        append(view,encode_png(np.rint(np.clip(rgba,0,255)).astype(np.uint8)))
    raw.extend(bytes(-len(raw)%4))
    doc['buffers'][0]['byteLength']=len(raw)
    write_vrm(target,doc,raw)


if __name__=='__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
