"""Measure skirt hem lift relative to the hips and intersections with leg skin."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def measure():
    scene=bpy.context.scene
    body=bpy.data.objects["Body"]
    rig=next(o for o in scene.objects if o.type=="ARMATURE")
    human=rig.data.vrm_addon_extension.vrm1.humanoid.human_bones
    hips=rig.pose.bones[human.hips.node.bone_name]
    scene.frame_set(scene.frame_start)
    body.data.calc_loop_triangles()
    rest=[body.matrix_world @ v.co for v in body.data.vertices]
    materials=[m.name for m in body.data.materials]
    skirt=[tuple(t.vertices) for t in body.data.loop_triangles if "_Bottoms_" in materials[t.material_index]]
    legs=[tuple(t.vertices) for t in body.data.loop_triangles
          if "_Body_00_SKIN" in materials[t.material_index] and max(rest[i].z for i in t.vertices)<1.055]
    skirt_vertices={i for triangle in skirt for i in triangle}
    hem_limit=min(rest[i].z for i in skirt_vertices)+.05
    hem=sorted(i for i in skirt_vertices if rest[i].z < hem_limit)
    assert skirt and legs and hem
    start=scene.frame_start
    rows=[]
    neutral=None
    for frame in range(start,scene.frame_end+1):
        scene.frame_set(frame)
        obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=obj.to_mesh()
        try:
            points=[obj.matrix_world @ v.co for v in mesh.vertices]
            local=(rig.matrix_world @ hips.matrix).inverted()
            up=(rig.matrix_world @ hips.bone.matrix_local).to_3x3().inverted() @ Vector((0,0,1))
            z=[(local @ points[i]).dot(up) for i in hem]
            if neutral is None:
                neutral=z
            rise=sorted((a-b)*1000 for a,b in zip(z,neutral))
            garment=BVHTree.FromPolygons(points,skirt,all_triangles=True)
            skin=BVHTree.FromPolygons(points,legs,all_triangles=True)
            rows.append({"frame":frame,"p95_hem_rise_mm":rise[round(.95*(len(rise)-1))],
                         "peak_hem_rise_mm":rise[-1],"leg_contact_pairs":len(garment.overlap(skin))})
        finally:
            obj.to_mesh_clear()
    return {"blend":Path(bpy.data.filepath).name,"hem_vertices":len(hem),"frames":rows}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    report=measure()
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(max(report["frames"],key=lambda row:row["p95_hem_rise_mm"]))
    print(max(report["frames"],key=lambda row:row["leg_contact_pairs"]))
