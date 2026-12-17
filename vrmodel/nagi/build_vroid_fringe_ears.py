"""Nagi alpha27. Tuck long locks behind the ears and fill the frontal part."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_face_refinement import reshape
from build_vroid_rear_hair import read_vrm, smooth, write_vrm

SHA = "6a52faaa6187d6369ace5bdbaacdd425fa785dde8a6c6db563192c39c40b25cc"


def style(points):
    x,y,z = points.T
    i = np.arange(len(x))
    def span(a,b):
        return (i>=a)&(i<b)
    center = span(3102,3460)|span(4784,4994)|span(5764,5872)

    brow = smooth(y,1.544,1.583)*(1-smooth(y,1.601,1.656))
    fill = smooth(y,1.542,1.564)*(1-smooth(y,1.603,1.65))
    u = x + center*fill*(.46*x+.002)
    u += span(3102,3218)*fill*(.008+.48*x)
    u += span(3218,3332)*fill*(.013+.49*x)
    u += span(4784,4994)*fill*(.009+.37*x)
    u += span(3340,3460)*fill*.006
    u -= span(5764,5872)*fill*.008
    u -= (span(4552,4776)|span(5642,5756)|span(4290,4410)|span(5002,5116)|span(6240,6354))*brow*x*.20
    u += span(5642,5756)*fill*.006
    u -= span(5002,5116)*fill*.008
    # Keep the short cheek locks in front, sweep longer hair behind the helix.
    ear = smooth(y,1.466,1.517)*(1-smooth(y,1.525,1.576))
    side = span(6920,8030)|span(21110,21490)|span(21910,22470)|span(16856,17584)
    back = ((i<1406)|(i>=6920))*(~side)*ear*smooth(abs(x),.058,.093)
    front = span(1406,6920)*(1-center)*ear
    u -= front*np.sign(x)*np.maximum(abs(x)-.078,0)*.68
    v = z-back*.009*.94*np.logaddexp(0,(z+.059)/.009)
    # Taper the locks in front of the ear.
    bridge = side*smooth(y,1.44,1.49)*(1-smooth(y,1.561,1.629))
    u -= bridge*np.sign(x)*np.maximum(abs(x)-.089,0)*.75
    v += bridge*.009*np.logaddexp(0,(-.019-z)/.009)*.74
    return np.column_stack((u,y,v))


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha27"
    attrs = next(p["attributes"] for mesh in model["meshes"] for p in mesh["primitives"] if p["material"]==13)
    def array(key):
        a = model["accessors"][attrs[key]]
        view = model["bufferViews"][a["bufferView"]]
        return np.ndarray((a["count"],3),"<f4",binary,view.get("byteOffset",0)+a.get("byteOffset",0),
                          (view.get("byteStride",12),4))
    points = array("POSITION")
    reshape(points,array("NORMAL"),style)
    model["accessors"][attrs["POSITION"]].update(min=points.min(0).tolist(),max=points.max(0).tolist())
    write_vrm(target,model,binary)


if __name__ == "__main__":
    build(*map(Path,sys.argv[sys.argv.index("--")+1:]))
