"""Use the same draw order as the resting arm on both sides of the point gesture."""
import sys,struct,shutil
from pathlib import Path
old,work=map(Path,sys.argv[1:3])
work.mkdir(exist_ok=True,parents=True)
layers={'ElbowUnderR':180,'UpperSleeveR':220,'HandR':245,'ForeSleeveR':250,'CuffR':260}
targets={'PointArm'+key:value for key,value in layers.items()}
for f in ['anchors.tsv','controls.tsv','list.txt']:
    shutil.copyfile(old/f,work/f)
for n in (old/'list.txt').read_text().splitlines():
    f=n+'.bin'
    if n not in targets:
        shutil.copyfile(old/f,work/f)
        continue
    b=bytearray((old/f).read_bytes())
    _,_,_,w,h,u,v=struct.unpack_from('>7i',b)
    j=28+4*(w*h+u+v)
    def string():
        global j
        size=struct.unpack_from('>H',b,j)[0]
        j+=2+size
        return b[j-size:j].decode()
    assert string()=='Root'
    assert struct.unpack_from('>i',b,j)[0]==1
    j+=4
    assert string()=='ParamArmPoint'
    count=struct.unpack_from('>i',b,j)[0]
    j+=4+4*count
    for _ in range(count):
        assert struct.unpack_from('>i',b,j)[0]==210
        struct.pack_into('>i',b,j,targets[n])
        if n=='PointArmElbowUnderR':
            # Match the rest pose underlay width and height around the moving joint.
            assert u*v==4
            q=struct.unpack_from('>8f',b,j+8)
            center=[sum(q[k::2])/4 for k in (0,1)]
            for i in range(4):
                x,y=q[2*i:2*i+2]
                struct.pack_into('>ff',b,j+8+8*i,center[0]+4+(x-center[0])*.66,center[1]+2+(y-center[1])*.84)
        j+=8+8*u*v
    assert j==len(b)
    (work/f).write_bytes(b)
    print(n,count,targets.pop(n))
assert not targets
