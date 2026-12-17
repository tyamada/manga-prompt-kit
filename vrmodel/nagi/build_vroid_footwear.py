"""Nagi alpha40: curved sock cuffs and warm leather loafers."""
from pathlib import Path
import sys, tempfile, struct, zlib
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm, smooth

SHA = '021f4b3ae0b765c34b82224d60b85888563b3484c4e9de54b323ed067d5fd459'


def socks(rgb):
    # Retain the skin atlas. Replace the old dark fabric and recover the
    # narrow exposed strip from the adjacent skin at the same longitude.
    h,w = rgb.shape[:2]
    y,x = np.ogrid[:h,:w]
    u = np.minimum(x,w-1-x)/w
    v = y/h
    fabric = (rgb[:,:,2] > rgb[:,:,0]+10) & (rgb[:,:,0]<100) & (v>.56)
    rgb[fabric] = [57,54,74]
    leg = (u<.241) & (v>.751)
    angle = (u-.182)*2*np.pi/.238
    front = np.cos(angle)
    # UV height compensates for the existing slope of the calf rings.
    edge = .7945 + .0036*front + .004*np.minimum(front,0)**2
    distance = (v-edge)*h
    skin = rgb[int(.749*h)].copy()
    band = leg & (distance<1)
    rgb[band] = np.broadcast_to(skin,rgb.shape)[band]
    rows,cols = np.where(leg & (distance> -1))
    d = distance[rows,cols]
    tone = 2.2*front[0,cols] - 3*smooth(d,75,395)
    tone -= 14*np.exp(-((d-1.3)/1.8)**2)
    tone += 3*np.exp(-((d-6)/3)**2)
    knit = [58,55,76] + tone[:,None]
    rgb[rows,cols] += (knit-rgb[rows,cols])*smooth(d,-1,1)[:,None]


def leather(rgb):
    h,w = rgb.shape[:2]
    y,x = np.mgrid[:h,:w]*512/h
    tone = rgb.mean(2)
    # Project the original welt line through the two side islands.
    seam = np.interp(x,[39,65,92,131,166,187,221,256,289,321,346,383,431,469,483],
                     [214,255,312,369,423,450,475,483,477,457,428,375,303,236,218])
    dist = y-seam
    pigment = np.clip((tone-44)*.81,-27,23)
    pigment -= 10*np.exp(-((dist+2)/2.4)**2)
    pigment -= 6*smooth(abs(x-256),30,68)*(y>300)
    # Broken reflection over the tongue and strap; curved glint below the apron.
    shine = np.exp(-((x-239-.09*(y-291))/9)**4)
    shine *= ((y>251)&(y<276) | (y>296)&(y<309) | (y>323)&(y<336) | (y>366)&(y<389))
    shine *= smooth(tone,19,45)
    shine += .9*np.exp(-((y-455+.013*(x-256)**2)/2.1)**2-((x-256)/31)**6)
    apron = np.sqrt(((x-256)/54)**2 + ((y-384)/60)**2)
    pigment -= 25*np.exp(-((apron-1)/.037)**2)*smooth(y,385,420)
    pigment -= 21*np.exp(-((y-311+.012*(x-256)**2)/3.4)**2-((x-256)/34)**6)
    pigment -= 15*np.exp(-((y-341+.007*(x-256)**2)/3.5)**2-((x-256)/57)**8)
    shade = [96,65,62] + pigment[:,:,None] + shine[:,:,None]*[58,44,39]
    sole = [52,38,36] + np.clip((tone-34)*.47,-15,15)[:,:,None]
    sole += (7*np.exp(-((dist-7)/3)**2))[:,:,None]
    weight = np.maximum(smooth(dist,-1,1),y<136)
    rgb[:] = shade+(sole-shade)*weight[:,:,None]


def shape(p,shoe):
    x,y,z = p.T
    center = 71+3*smooth(z,-36,48)
    half = abs(x)-center
    if shoe:
        toe = smooth(z,12,104)
        width = 1.10+.08*toe-.045*smooth(z,5,60)*(1-smooth(y,0,26))
        lift = 2.4*smooth(z,0,70)*(half/36)**2*(1-smooth(y,12,48))
        lift += .17*y*smooth(y,0,44)
        depth = z+2*toe
    else:
        width = np.interp(y,[0,65,97,125,170,280,393,420,485],
                          [1,1,.937,1.02,1.03,1.07,1.08,1.065,1])
        lift = 0
        depth = z
    return np.column_stack((np.sign(x)*(center+half*width),y+lift,depth))


def png(rgba):
    def block(tag,b):
        return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))
    h,w = rgba.shape[:2]
    header = struct.pack('>IIBBBBB',w,h,8,6,0,0,0)
    pixels = b''.join(bytes(1)+row.tobytes() for row in rgba)
    return (bytes.fromhex('89504e470d0a1a0a')+block(b'IHDR',header)
            +block(b'IDAT',zlib.compress(pixels,7))+block(b'IEND',b''))


def build(source,target):
    doc,raw = read_vrm(source,SHA)
    doc['extensions']['VRMC_vrm']['meta']['version'] = 'v01-alpha40'

    def read(i,n):
        acc = doc['accessors'][i]
        view = doc['bufferViews'][acc['bufferView']]
        dtype = {5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
        return np.ndarray((acc['count'],n),dtype,raw,view['byteOffset']+acc.get('byteOffset',0))

    def reshape(k):
        part, = [p for m in doc['meshes'] for p in m['primitives'] if p['material']==k]
        idx = part['attributes']['POSITION']
        pos = read(idx,3)
        nor = read(part['attributes']['NORMAL'],3)
        ids = np.unique(read(part['indices'],1))
        ids = ids[pos[ids,1]<.485]
        p = pos[ids].astype(float)*1000
        q = shape(p,k==11)
        print(k, q.min(0),q.max(0))
        pos[ids] = q/1000
        jac = np.stack([(shape(p+d,k==11)-shape(p-d,k==11))/.02 for d in np.eye(3)*.01],2)
        assert np.all(np.linalg.det(jac)>0)
        normals = np.linalg.solve(jac.transpose(0,2,1),nor[ids,:,None])[...,0]
        nor[ids] = normals/np.linalg.norm(normals,axis=1)[:,None]
        doc['accessors'][idx].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())

    for k,paint in ((7,socks),(11,leather)):
        reshape(k)
        m = doc['materials'][k]
        tex = m['pbrMetallicRoughness']['baseColorTexture']['index']
        view = doc['bufferViews'][doc['images'][doc['textures'][tex]['source']]['bufferView']]
        start = view['byteOffset']
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp,'cloth.png')
            path.write_bytes(raw[start:start+view['byteLength']])
            im = bpy.data.images.load(str(path))
            im.colorspace_settings.name = 'Non-Color'
            w,h = im.size
            a = np.empty(w*h*4,dtype=np.float32)
            im.pixels.foreach_get(a)
            rgba = a.reshape(h,w,4)[::-1].copy()*255
            bpy.data.images.remove(im)
            paint(rgba[:,:,:3])
            data = png(np.rint(np.clip(rgba,0,255)).astype(np.uint8))
        view.update(byteOffset=len(raw),byteLength=len(data))
        raw.extend(data)
        raw.extend(bytes(-len(raw)%4))
    doc['buffers'][0]['byteLength'] = len(raw)
    write_vrm(target,doc,raw)


if __name__ == '__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
