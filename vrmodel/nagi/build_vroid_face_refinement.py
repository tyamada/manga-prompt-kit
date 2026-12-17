"""Refine Nagi's fringe, cheeks, eyes and brows on the alpha22 VRM."""
from pathlib import Path
import sys
import tempfile

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, smooth, write_vrm
from build_vroid_uniform import encode_png

SOURCE_SHA = "9dc41547a1be2428f3f6c6721fe0c004d7e6a4899ec31a52deb6f190f284a5c8"


def fringe(points):
    x, y, z = points.T
    # Vertex spans are paired inner/outer ribbons in the pinned VRoid export.
    idx = np.arange(len(points))
    right = np.zeros_like(x)
    for first, end in [(3590,3722), (4156,4410), (5002,5116), (5246,5366),
                       (5508,5634), (6118,6500), (6794,6920)]:
        right[first:end] = 1
    center = ((idx >= 3102) & (idx < 3460)) | ((idx >= 4784) & (idx < 4994)) | ((idx >= 5764) & (idx < 5872))
    left = ((idx >= 4552) & (idx < 4776)) | ((idx >= 5642) & (idx < 5756)) | ((idx >= 5880) & (idx < 5988))
    weight = 1-smooth(y,1.531,1.641)
    temple = right * (1-smooth(y,1.535,1.646))
    # Fill the part above the nose and let the tips follow the brow arches.
    sweep = 1-smooth(y,1.537,1.650)
    x_new = x + temple*(.073 - .74*x) + center*weight*(.002-.43*x)
    x_new -= left*sweep*(.065+.48*x)
    x_new += center*.006*np.exp(-((y-1.578)/.034)**2)
    x_new -= ((idx >= 4784) & (idx < 4994))*.009*sweep
    x_new += ((idx >= 3102) & (idx < 3218))*.005*sweep
    x_new -= left*.018*np.exp(-((y-1.593)/.029)**2)
    crown = np.exp(-((y-1.577)/.034)**2)
    x_new += center*crown*.012
    x_new -= ((idx >= 4784) & (idx < 4994))*crown*.016
    x_new -= center*.004*weight
    x_new += center*.004*(1-smooth(y,1.531,1.558))
    y_new = y + left*weight*.002 - center*weight*.003
    z_new = z - temple*.011 - center*weight*.001 - left*weight*.015
    return np.column_stack((x_new,y_new,z_new))


def reshape(points, normals, transform):
    original = points.astype(np.float64)
    axes = np.eye(3)*1e-6
    jac = np.stack([(transform(original+a)-transform(original-a))/2e-6 for a in axes],axis=2)
    assert np.linalg.det(jac).min() > .02
    mapped = np.linalg.solve(jac.transpose(0,2,1),normals.copy()[...,None])[...,0]
    normals[:] = mapped / np.maximum(np.linalg.norm(mapped,axis=1)[:,None],1e-9)
    points[:] = transform(original)


def recolor(model, binary, material_id, palette):
    mat = model["materials"][material_id]
    texture = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = model["images"][model["textures"][texture]["source"]]
    view = model["bufferViews"][image["bufferView"]]
    offset = view.get("byteOffset",0)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp,"source.png")
        path.write_bytes(binary[offset:offset+view["byteLength"]])
        bitmap = bpy.data.images.load(str(path))
        bitmap.colorspace_settings.name = "Non-Color"
        width,height = bitmap.size
        rgba = np.empty(width*height*4,dtype=np.float32)
        bitmap.pixels.foreach_get(rgba)
        bpy.data.images.remove(bitmap)
    pixels = rgba.reshape(height,width,4)[::-1].copy()*255
    tone = pixels[:,:,:3].mean(axis=2)
    for channel, values in enumerate(zip(*palette)):
        pixels[:,:,channel] = np.interp(tone,[0,40,80,130,200,255],values)
    png = encode_png(np.clip(np.rint(pixels),0,255).astype(np.uint8))
    binary.extend(bytes(-len(binary)%4))
    view.update(byteOffset=len(binary),byteLength=len(png))
    binary.extend(png)


def build(source,target):
    model,binary = read_vrm(source,SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha26"
    primitives = {p["material"]:p for mesh in model["meshes"] for p in mesh["primitives"]}

    def array(index):
        a = model["accessors"][index]
        view = model["bufferViews"][a["bufferView"]]
        offset = view.get("byteOffset",0)+a.get("byteOffset",0)
        dtype = np.dtype({5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]])
        size = 3 if a["type"]=="VEC3" else 1
        return np.ndarray((a["count"],size),dtype,binary,offset,
                          (view.get("byteStride",size*dtype.itemsize),dtype.itemsize))

    face = primitives[3]
    ids = {i:np.unique(array(primitives[i]["indices"])) for i in range(7)}

    def facial_shape(points):
        x,y,z = points.T
        out = points.copy()
        lower = smooth(y,1.430,1.461)*(1-smooth(y,1.461,1.516))*smooth(z,-.016,.034)
        out[:,0] *= 1-.058*lower
        out[:,1] += .0025*(1-smooth(y,1.430,1.451))*smooth(z,.025,.059)
        for i in (1,2):
            eye = ids[i]
            out[eye,0] = .89*x[eye] + .11*np.sign(x[eye])*.040
        brow = ids[5]
        out[brow,1] = 1.559 + .67*(y[brow]-1.560) - .15*(abs(x[brow])-.043) - 6.2*(abs(x[brow])-.043)**2
        return out

    for material, transform in [(13,fringe),(3,facial_shape)]:
        attrs = primitives[material]["attributes"]
        points = array(attrs["POSITION"])
        original = points.astype(np.float64)
        reshape(points,array(attrs["NORMAL"]),transform)
        model["accessors"][attrs["POSITION"]].update(min=points.min(0).tolist(),max=points.max(0).tolist())
        if material == 3:
            for index in {t["POSITION"] for t in face["targets"]}:
                delta = array(index)
                delta[:] = transform(original+delta)-transform(original)
                model["accessors"][index].update(min=delta.min(0).tolist(),max=delta.max(0).tolist())
    recolor(model,binary,1,[(12,10,30),(49,44,88),(103,96,166),(159,151,208),(208,205,239),(250,248,255)])
    recolor(model,binary,5,[(13,11,24),(31,26,45),(52,44,68),(74,66,88),(117,109,130),(180,175,198)])
    binary.extend(bytes(-len(binary)%4))
    model["buffers"][0]["byteLength"] = len(binary)
    write_vrm(target,model,binary)


if __name__ == "__main__":
    build(*map(Path,sys.argv[sys.argv.index("--")+1:]))
