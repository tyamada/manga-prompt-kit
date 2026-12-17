"""Run with Blender 5.3 on the motion blend. Evaluated meshes, world coordinates."""
import bpy, csv, statistics
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
cache={}
def meshes(name,tokens):
    ob=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ob.data
    if name not in cache:
        m.calc_loop_triangles()
        cache[name]=[[t.vertices[:] for t in m.loop_triangles if token in m.materials[t.material_index].name] for token in tokens]
        assert all(cache[name])
    mat=ob.matrix_world
    pts=[mat@v.co for v in m.vertices]
    return pts,[BVHTree.FromPolygons(pts,faces,all_triangles=True) for faces in cache[name]]
tips={}
out=Path(bpy.data.filepath).with_name('nagi-vroid-v02-alpha05-clearance.csv')
with out.open('w',newline='') as file:
    for f in range(1,193):
        s.frame_set(f)
        _,cloth=meshes('Body',['_Tops_','_Bottoms_','_Tie_'])
        row={'frame':f}
        for name in ['Locks.L','Locks.R','Back','Temple.L','Temple.R']:
            pts,(tree,)=meshes('Nagi.Hair.'+name,[''])
            for c,label in zip(cloth,['blouse','skirt','tie']):
                row[name+'_'+label]=len(tree.overlap(c))
            if name.startswith('Locks'):
                if f==1:
                    low=min(p.z for p in pts)
                    tips[name]=[i for i,p in enumerate(pts) if p.z<low+.0005]
                # Median signed depth of each 10 mm chest section.
                bands={}
                for x,y,z in pts:
                    if 1.18<=z<1.32:
                        hit=cloth[0].ray_cast((x,-.5,z),(0,1,0))[0]
                        if hit is not None:
                            bands.setdefault(int(z*100),[]).append(1000*(hit.y-y))
                row[name+'_bands']=len(bands)
                row[name+'_max_band_mm']=round(max(statistics.median(v) for v in bands.values()),2) if bands else ''
                gaps=[]
                nearest=[]
                for i in tips[name]:
                    x,y,z=pts[i]
                    hit=cloth[0].ray_cast((x,-.5,z),(0,1,0))[0]
                    if hit is not None:
                        gaps.append(1000*(hit.y-y))
                    nearest.append(1000*cloth[0].find_nearest(pts[i])[3])
                row[name+'_rays']=len(gaps)
                row[name+'_total']=len(nearest)
                row[name+'_depth_mm']=round(statistics.median(gaps),2) if gaps else ''
                row[name+'_nearest_mm']=round(statistics.median(nearest),2)
        if f==1:
            writer=csv.DictWriter(file,fieldnames=row,lineterminator='\n')
            writer.writeheader()
        writer.writerow(row)
        file.flush()
