"""Reduce skirt hem lift by blending lower-panel weights toward the hips."""
import argparse
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, smooth, write_vrm

SOURCE_SHA="284bc53aa636346e87616223ec9de46a3a999dfb5898ee31a8f745aa6d1a6aa6"


def buffer_array(model, binary, index, columns, dtype):
    accessor=model["accessors"][index]
    view=model["bufferViews"][accessor["bufferView"]]
    offset=view.get("byteOffset",0)+accessor.get("byteOffset",0)
    width=np.dtype(dtype).itemsize
    return np.ndarray((accessor["count"],columns),dtype,binary,offset,
                      (view.get("byteStride",columns*width),width))


def skirt_shape(points, flare):
    x,y,z=np.moveaxis(points,-1,0)
    lower=1-smooth(y,.86,.995)
    front=smooth(z,.005,.09)
    return np.stack((x*(1+.055*lower*front),y,z+flare*lower*front),axis=-1)


def build(source,output,blend,flare,drag):
    model,binary=read_vrm(source,SOURCE_SHA)
    ext=model["extensions"]
    vrm=ext["VRMC_vrm"]
    vrm["meta"]["version"]="v01-alpha22"
    body,= [n for n in model["nodes"] if n["name"]=="Body"]
    primitives=model["meshes"][body["mesh"]]["primitives"]
    skirt,= [p for p in primitives if "_Bottoms_" in model["materials"][p["material"]]["name"]]

    def vertex_indices(primitive):
        index=primitive["indices"]
        gltf_type=model["accessors"][index]["componentType"]
        dtype={5123:"<u2",5125:"<u4"}[gltf_type]
        return np.unique(buffer_array(model,binary,index,1,dtype))

    ids=vertex_indices(skirt)
    assert all(not np.intersect1d(ids,vertex_indices(p)).size for p in primitives if p is not skirt)
    attributes=skirt["attributes"]
    positions=buffer_array(model,binary,attributes["POSITION"],3,"<f4")
    normals=buffer_array(model,binary,attributes["NORMAL"],3,"<f4")
    joints=buffer_array(model,binary,attributes["JOINTS_0"],4,"<u2")
    weights=buffer_array(model,binary,attributes["WEIGHTS_0"],4,"<f4")
    slots=model["skins"][body["skin"]]["joints"]
    hips=slots.index(vrm["humanoid"]["humanBones"]["hips"]["node"])
    leg_slots={i for i,node in enumerate(slots)
               if model["nodes"][node]["name"].endswith(("_UpperLeg","_SkirtBack_01","_SkirtSide_01","_SkirtFront_01"))}

    original_z=positions[:,2].copy()
    original=positions[ids].astype(np.float64)
    positions[ids]=skirt_shape(original,flare)
    axes=np.eye(3)*1e-5
    jacobian=np.stack([(skirt_shape(original+axis,flare)-skirt_shape(original-axis,flare))/2e-5
                       for axis in axes],axis=2)
    mapped=np.linalg.solve(jacobian.transpose(0,2,1),normals[ids][...,None])[...,0]
    normals[ids]=mapped/np.linalg.norm(mapped,axis=1)[:,None]
    model["accessors"][attributes["POSITION"]].update(min=positions.min(axis=0).tolist(),max=positions.max(axis=0).tolist())

    for index in ids:
        fraction=blend*(1-smooth(positions[index,1],.865,.995))*smooth(original_z[index],-.018,.055)
        if fraction <= 0:
            continue
        updated=defaultdict(float)
        for joint,weight in zip(joints[index],weights[index]):
            if weight <= 0:
                continue
            transfer=weight*fraction if joint in leg_slots else 0
            updated[int(joint)]+=weight-transfer
            if transfer:
                updated[hips]+=transfer
        top=sorted(updated.items(),key=lambda pair:pair[1],reverse=True)[:4]
        total=sum(weight for _,weight in top)
        joints[index]=[joint for joint,_ in top]+[0]*(4-len(top))
        weights[index]=[weight/total for _,weight in top]+[0]*(4-len(top))

    for spring in ext["VRMC_springBone"]["springs"]:
        if spring.get("name")=="Skirt" and "SkirtBack" not in model["nodes"][spring["joints"][0]["node"]]["name"]:
            for joint in spring["joints"][:-1]:
                joint["dragForce"]=drag
    write_vrm(output,model,binary)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--blend",type=float,default=.32)
    parser.add_argument("--flare",type=float,default=.03)
    parser.add_argument("--drag",type=float,default=.55)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--")+1:])))
