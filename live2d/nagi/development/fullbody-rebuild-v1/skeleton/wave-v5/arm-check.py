import bpy, csv, json, math
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parent
nodes = json.loads((D.parent/'common-v6/skeleton.json').read_text(encoding='utf8'))['poses'][0]['nodes']
motion = json.loads((D/'motion.json').read_text(encoding='utf8'))['positions']
bpy.ops.wm.open_mainfile(filepath=str(D/'Wave-v5.blend'))
scene = bpy.context.scene
assert (scene.frame_start, scene.frame_end, scene.render.fps) == (0, 81, 30)
rig = scene.objects['Nagi169_Wave_v5']
norm = np.linalg.norm
rows = []
for tick in range(81*8+1):
    f, part = divmod(tick, 8)
    scene.frame_set(f, subframe=part/8)
    obj = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def cm(v):
        return np.array(obj.matrix_world @ v, dtype=float)*100
    for side in ('.R', '.L'):
        sh, up, fore, aux, palm = [obj.pose.bones[k+side] for k in ('shoulder','elbow','wrist','pronation','palm')]
        gap = error = scale = 0.
        for bone in (up,fore,aux,palm):
            assert bone.parent.name == nodes[bone.name]['parent']
            assert bone.bone.bbone_segments == 1
            gap = max(gap, norm(cm(bone.head)-cm(bone.parent.tail)))
            scale = max(scale, max(abs(v-1) for v in bone.scale))
            error = max(error, abs(norm(cm(bone.tail)-cm(bone.head))-nodes[bone.name]['lengthCm']))
        a,b,c,m = [cm(k.tail) for k in (sh,up,fore,aux)]
        export = ''
        if not part:
            export = max(norm(cm(k.tail)[[0,2,1]]-motion[k.name][f]) for k in (sh,up,fore,aux,palm))
        u,v = b-a,c-b
        upper,lower = norm(u),norm(v)
        bend = math.degrees(math.atan2(norm(np.cross(u,v)),u@v))
        mid = norm(m-(b+c)/2)
        error = max(error,abs(upper-nodes[up.name]['lengthCm']),abs(lower-nodes[fore.name]['lengthCm']))
        rows.append([tick/8,side[1],upper,lower,upper+lower,norm(c-a),norm(u[[0,2]]),norm(v[[0,2]]),bend,error,gap,mid,scale,export])
header = 'frame side upperCm forearmCm sumCm reachCm frontUpperCm frontForearmCm elbowFlexDeg maxLengthErrorCm gapCm midpointErrorCm scaleError motionErrorCm'.split()
with (D/'arm-check.csv').open('w',encoding='utf-8-sig',newline='') as h:
    w = csv.writer(h,lineterminator='\n')
    w.writerow(header)
    for row in rows:
        w.writerow([round(float(v),10) if isinstance(v,(float,np.floating)) else v for v in row])
for side in 'RL':
    group = [r for r in rows if r[1]==side]
    assert len(group)==649
    for i in range(2,len(header)):
        values = [r[i] for r in group if r[i]!='']
        print(side,header[i],min(values),max(values))
assert all(all(math.isfinite(v) and v<.0001 for v in r[9:] if v!='') for r in rows)
