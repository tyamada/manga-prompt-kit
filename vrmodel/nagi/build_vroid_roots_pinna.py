"""Refine Nagi alpha27's hair roots and ear contours on the pinned VRoid mesh."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_face_refinement import reshape
from build_vroid_rear_hair import read_vrm, smooth, write_vrm

SHA = "319e98489cc9ab7004023d91b6a429129d301b39fb727439e784ade3af83737e"


def hair(points):
    x,y,z = points.T
    i = np.arange(len(x))
    def span(a,b):
        return (i>=a)&(i<b)
    # Overlap the paired VRoid ribbons only above the brows.
    root = smooth(y,1.579,1.605)*(1-smooth(y,1.635,1.668))
    u = x + root*(span(3102,3218)*(.69*x) +
                  span(3218,3332)*(.56*x+.007) +
                  span(5764,5872)*(.94*x-.022) -
                  span(6118,6240)*(.003+1.05*(.045-.78*(y-1.618)-x)) +
                  span(5246,5366)*(.46*x-.026))
    v = z + root*(span(3102,3460)*.006+span(5764,5872)*.004+span(6118,6240)*.003)
    # Leave the outside of the ear visible between the side locks.
    band = smooth(y,1.464,1.502)*(1-smooth(y,1.540,1.580))
    side = span(6920,8030)|span(21110,21490)|span(21910,22470)|span(16856,17584)
    u -= side*band*np.sign(x)*smooth(abs(x),.071,.094)*.003
    back = ((i<1406)|(i>=6920))&~side
    v -= back*band*smooth(abs(x),.082,.102)*.004
    return np.column_stack((u,y,v))


def ears(points):
    x,y,z = points.T
    weight = (smooth(abs(x),.072,.095)*(1-smooth(z,-.021,-.003))*
              smooth(y,1.443,1.483)*(1-smooth(y,1.545,1.562)))
    height = y-1.517
    u = x-np.sign(x)*weight*(.006+3.1*height**2)
    rim = smooth(abs(x),.089,.106)*weight
    u -= np.sign(x)*rim*(.003+.003*np.minimum((height/.023)**2,1))
    h = y+weight*(.007-.29*height)
    return np.column_stack((u,h,z+weight*.004+rim*.009))


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha28"
    def array(index):
        a = model["accessors"][index]
        view = model["bufferViews"][a["bufferView"]]
        return np.ndarray((a["count"],3),"<f4",binary,view.get("byteOffset",0)+a.get("byteOffset",0),
                          (view.get("byteStride",12),4))
    def bounds(index):
        data = array(index)
        model["accessors"][index].update(min=data.min(0).tolist(),max=data.max(0).tolist())
    for mat,transform in [(13,hair),(3,ears)]:
        p = next(p for mesh in model["meshes"] for p in mesh["primitives"] if p["material"]==mat)
        attrs = p["attributes"]
        points = array(attrs["POSITION"])
        origin = points.astype(np.float64)
        reshape(points,array(attrs["NORMAL"]),transform)
        bounds(attrs["POSITION"])
        for index in {t["POSITION"] for t in p.get("targets",[])}:
            delta = array(index)
            delta[:] = transform(origin+delta)-transform(origin)
            bounds(index)
    write_vrm(target,model,binary)


if __name__ == "__main__":
    build(*map(Path,sys.argv[sys.argv.index("--")+1:]))
