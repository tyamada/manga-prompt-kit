"""Add two skinned front locks to Nagi's v01-alpha05 VRM."""
from copy import deepcopy
from functools import cache
from pathlib import Path
import sys

import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.geometry import interpolate_bezier

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, smooth, write_vrm


SOURCE_SHA = "106d0004d2e210ab085e1bdee66faa340ef1c37eae8946bab4eaafa98dcabcc8"
RINGS = 33
SIDES = 10
JOINT_STEPS = (0, 10, 21, 32)


def accessor(model, binary, rows, dtype, component, kind, target=None, bounds=False):
    values = np.array(rows, dtype=dtype)
    binary.extend(b"\0" * (-len(binary) % 4))
    view = {"buffer": 0, "byteOffset": len(binary), "byteLength": values.nbytes}
    if target is not None:
        view["target"] = target
    index = len(model["accessors"])
    item = {"bufferView": len(model["bufferViews"]), "componentType": component,
            "count": len(values), "type": kind}
    if bounds:
        item.update(min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
    model["bufferViews"].append(view)
    model["accessors"].append(item)
    binary.extend(values.tobytes())
    return index


def path(side):
    # Two joined cubics keep the lock close to the temple and forward of the shirt.
    def v(x, y, z):
        return Vector((side * x, y, z))

    first = interpolate_bezier(v(.098,1.548,-.015), v(.115,1.504,.006),
                               v(.131,1.428,.055), v(.128,1.360,.101), 17)
    end_y = 1.139 if side > 0 else 1.158
    second = interpolate_bezier(first[-1], v(.125,1.292,.152),
                                v(.114,1.218,.145), v(.098,end_y,.111), 17)
    return first + second[1:]


def mesh_rows(centerline, indexes):
    points, normals, texcoords, joints, weights, triangles = [], [], [], [], [], []
    steps = np.array(JOINT_STEPS)
    for ring, center in enumerate(centerline):
        tangent = (centerline[min(ring+1,RINGS-1)] - centerline[max(ring-1,0)]).normalized()
        across = Vector((0,0,1)).cross(tangent).normalized()
        front = tangent.cross(across).normalized()
        t = ring / (RINGS - 1)
        # Keep a broad visible face and a narrow rounded cross-section.
        width = .0158 * (.77 + .32*np.sin(np.pi*t)) * (1-t)**.6 + .00035
        width *= .22 + .78 * smooth(t, 0, .22)
        depth = width * .30
        segment = min(int(np.searchsorted(steps, ring, side="right"))-1, len(steps)-2)
        blend = float((ring-steps[segment]) / (steps[segment+1]-steps[segment]))
        for j in range(SIDES+1):
            theta = j * 2*np.pi / SIDES
            cs, sn = np.cos(theta), np.sin(theta)
            points.append(tuple(center + across*(width*cs) + front*(depth*sn)))
            normals.append(tuple((across*(cs/width) + front*(sn/depth)).normalized()))
            texcoords.append((.18+.64*j/SIDES, .10+.81*t))
            joints.append((indexes[segment],indexes[segment+1],0,0))
            weights.append((1-blend,blend,0,0))
            if ring and j < SIDES:
                a = (ring-1)*(SIDES+1) + j
                b = ring*(SIDES+1) + j
                triangles.extend((a,a+1,b,b,a+1,b+1))
    return points, normals, texcoords, joints, weights, triangles


def add_lock(model, binary, mesh, material, skin, inverse_rows, head, head_world, side):
    rest_path = path(side)
    parent = head
    parent_world = head_world.copy()
    indices = []
    nodes = []
    letter = "L" if side > 0 else "R"
    for segment, step in enumerate(JOINT_STEPS):
        world = head_world.copy()
        world.translation = rest_path[step]
        node = len(model["nodes"])
        model["nodes"].append({
            "name": f"Nagi_FrontLock_{letter}_{segment+1}",
            "translation": list((parent_world.inverted() @ world).translation),
        })
        model["nodes"][parent].setdefault("children", []).append(node)
        parent, parent_world = node, world
        indices.append(len(skin["joints"]))
        nodes.append(node)
        skin["joints"].append(node)
        inverse_rows.append(np.asarray(world.inverted()).T.ravel())

    springs = model["extensions"]["VRMC_springBone"]
    template = next(s for s in springs["springs"] if s.get("name") == "Hair")
    dynamics = {"hitRadius":.009, "stiffness":.58, "gravityPower":.06,
                "gravityDir":[0,-1,0], "dragForce":.52}
    springs["springs"].append({
        "name":f"Nagi front lock {letter}",
        "joints":[dict(node=node,**dynamics) for node in nodes[:-1]]+[{"node":nodes[-1]}],
        "colliderGroups":template["colliderGroups"],
        "center":template["center"],
    })
    p,n,uv,j,w,faces = mesh_rows(rest_path, indices)
    attrs = {
        "POSITION":accessor(model,binary,p,"<f4",5126,"VEC3",34962,True),
        "NORMAL":accessor(model,binary,n,"<f4",5126,"VEC3",34962),
        "TEXCOORD_0":accessor(model,binary,uv,"<f4",5126,"VEC2",34962),
        "JOINTS_0":accessor(model,binary,j,"<u2",5123,"VEC4",34962),
        "WEIGHTS_0":accessor(model,binary,w,"<f4",5126,"VEC4",34962),
    }
    mesh["primitives"].append({"attributes":attrs,
        "indices":accessor(model,binary,faces,"<u2",5123,"SCALAR",34963),
        "material":material,"mode":4})


def build(source, target):
    model, binary = read_vrm(source, SOURCE_SHA)
    vrm = model["extensions"]["VRMC_vrm"]
    vrm["meta"]["version"] = "v01-alpha06"
    head = vrm["humanoid"]["humanBones"]["head"]["node"]
    nodes = model["nodes"]
    parents = {child:i for i,n in enumerate(nodes) for child in n.get("children", [])}

    @cache
    def world(i):
        n = nodes[i]
        x,y,z,w = n.get("rotation", (0,0,0,1))
        local = Matrix.LocRotScale(Vector(n.get("translation", (0,0,0))),
                                   Quaternion((w,x,y,z)),
                                   Vector(n.get("scale", (1,1,1))))
        return world(parents[i]) @ local if i in parents else local

    entry = next(n for n in nodes if n.get("name") == "Hair" and "skin" in n)
    mesh = model["meshes"][entry["mesh"]]
    skin = model["skins"][entry["skin"]]
    info = model["accessors"][skin["inverseBindMatrices"]]
    view = model["bufferViews"][info["bufferView"]]
    start = view.get("byteOffset",0) + info.get("byteOffset",0)
    inverse_rows = list(np.frombuffer(bytes(binary),dtype="<f4",offset=start,
                                    count=16*info["count"]).reshape(-1,16))
    material = deepcopy(model["materials"][mesh["primitives"][0]["material"]])
    material["name"] = "Nagi | Front locks"
    material["emissiveFactor"] = [c * .72 for c in material["emissiveFactor"]]
    index = len(model["materials"])
    model["materials"].append(material)
    for side in (-1,1):
        add_lock(model,binary,mesh,index,skin,inverse_rows,head,world(head),side)
    skin["inverseBindMatrices"] = accessor(model,binary,inverse_rows,"<f4",5126,"MAT4")
    model["buffers"][0]["byteLength"] = len(binary)
    write_vrm(target,model,binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--")+1:]))
