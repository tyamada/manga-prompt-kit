"""Save the registered new source layers as an editable RGBA Photoshop file."""
from pathlib import Path
import struct

from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1282, 1824


def u32(n):
    return struct.pack('>I',n)


def pascal(name):
    data = name.encode('ascii')[:255]
    p = bytes([len(data)]) + data
    return p + bytes((-len(p))%4)


def layers():
    lines = (ROOT/'parts/parts.tsv').read_text().splitlines()
    records = (line.split('\t') for line in lines if line)
    for name,role,x,y,w,h,order in sorted(records,key=lambda r:int(r[-1]),reverse=True):
        rgba = Image.open(ROOT/'parts'/f'{name}.png').convert('RGBA')
        yield name,role,rgba,int(x),int(y)


def write():
    entries=list(layers())
    canvas=Image.new('RGBA',(WIDTH,HEIGHT))
    for name,role,rgba,x,y in reversed(entries):
        if name!='PalmLinesR' and role!='BowPaintAnchor':
            canvas.alpha_composite(rgba,(x,y))
    records=[]
    channels=[]
    for name,role,rgba,x,y in entries:
        pixels=np.array(rgba)
        width,height=rgba.size
        planes=[pixels[:,:,i].tobytes() for i in range(4)]
        ids=(0,1,2,-1)
        channel_records=b''.join(struct.pack('>hI',i,len(p)+2) for i,p in zip(ids,planes))
        more=bytes(8)+pascal(name)
        record=struct.pack('>iiiiH',y,x,y+height,x+width,4)+channel_records
        record+=b'8BIMnorm'+bytes((255,0,2 if name=='PalmLinesR' or role=='BowPaintAnchor' else 0,0))
        records.append(record+u32(len(more))+more)
        channels.extend(b'\x00\x00'+plane for plane in planes)
    layer_info=struct.pack('>h',-len(entries))+b''.join(records)+b''.join(channels)
    layer_info+=bytes(len(layer_info)%2)
    layer_and_mask=u32(len(layer_info))+layer_info+bytes(4)
    header=struct.pack('>4sH6xHIIHH',b'8BPS',1,4,HEIGHT,WIDTH,8,3)
    composite=b''.join(np.array(canvas)[:,:,i].tobytes() for i in range(4))
    path=ROOT/'art'/'kurumi-3d-bone-bow-art-aligned-v1.psd'
    path.write_bytes(header+bytes(8)+u32(len(layer_and_mask))+layer_and_mask+b'\x00\x00'+composite)
    with Image.open(path) as document:
        assert document.size==(WIDTH,HEIGHT)
        assert document.n_frames==len(entries)
    print(f'{path.name}: {len(entries)} editable layers')


if __name__=='__main__':
    write()
