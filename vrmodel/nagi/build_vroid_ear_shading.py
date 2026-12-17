"""Nagi alpha29. Route front locks ahead of the ears and shade the inner pinnae."""
from pathlib import Path
import sys
import tempfile
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_face_refinement import reshape
from build_vroid_rear_hair import read_vrm, smooth, write_vrm
from build_vroid_uniform import encode_png

SHA = "24f572d48990106fef658c963b9f860103fd3295e63835dab90e86c5c7e6ba3d"


def sweep(points):
    x,y,z = points.T
    w = smooth(y,1.386,1.501)
    upper = smooth(y,1.525,1.55)
    width = .079+.006*upper
    side = width+.40*(abs(x)-(.104+.28*(1.533-y)))
    u = np.sign(x)*((1-w)*abs(x)+w*side)
    depth = .048+.12*(1.518-y)
    return np.column_stack((u,y,z+w*(depth-.55*z-.45*(.001+.54*(1.521-y)))))



def shade(model, binary):
    mat = model["materials"][3]
    tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    assert tex == mat["extensions"]["VRMC_materials_mtoon"]["shadeMultiplyTexture"]["index"]
    image = model["images"][model["textures"][tex]["source"]]
    view = model["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset",0)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp,"base.png")
        path.write_bytes(binary[start:start+view["byteLength"]])
        bitmap = bpy.data.images.load(str(path))
        bitmap.colorspace_settings.name = "Non-Color"
        width,height = bitmap.size
        rgba = np.empty(width*height*4,dtype=np.float32)
        bitmap.pixels.foreach_get(rgba)
        bpy.data.images.remove(bitmap)
    pixels = rgba.reshape(height,width,4)[::-1].copy()*255
    # Paired ear islands in the top corners of the pinned face atlas.
    y,x = np.ogrid[:height,:width]
    u = np.minimum(x+.5,width-x-.5)/width
    v = (y+.5)/height
    def oval(cx,cy,rx,ry,slope):
        r = ((u-cx)/rx)**2+((v-cy+slope*(u-cx))/ry)**2
        return 1-smooth(r,.48,1.05)
    bowl = oval(.092,.074,.061,.044,.14)
    fold = oval(.077,.071,.039,.025,.04)
    lobe = oval(.138,.070,.026,.024,.38)
    mask = .36*bowl+.24*fold+.15*lobe
    rgb = pixels[:,:,:3]
    crease = np.clip((228-rgb[:,:,1])/39,0,1)
    rgb -= mask[:,:,None]*(1+.65*crease[:,:,None])*np.array([44,103,104])
    png = encode_png(np.clip(np.rint(pixels),0,255).astype(np.uint8))
    binary.extend(bytes(-len(binary)%4))
    view.update(byteOffset=len(binary),byteLength=len(png))
    binary.extend(png)
    binary.extend(bytes(-len(binary)%4))
    model["buffers"][0]["byteLength"] = len(binary)


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha29"
    def array(index):
        a = model["accessors"][index]
        view = model["bufferViews"][a["bufferView"]]
        return np.ndarray((a["count"],3),"<f4",binary,view.get("byteOffset",0)+a.get("byteOffset",0),
                          (view.get("byteStride",12),4))
    locks = [p["attributes"] for mesh in model["meshes"] for p in mesh["primitives"] if p["material"]==14]
    assert len(locks)==2
    for attrs in locks:
        points = array(attrs["POSITION"])
        reshape(points,array(attrs["NORMAL"]),sweep)
        model["accessors"][attrs["POSITION"]].update(min=points.min(0).tolist(),max=points.max(0).tolist())
    del points
    shade(model,binary)
    write_vrm(target,model,binary)


if __name__ == "__main__":
    build(*map(Path,sys.argv[sys.argv.index("--")+1:]))
