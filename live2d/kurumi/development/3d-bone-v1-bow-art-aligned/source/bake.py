"""Sample 3D bone poses into Cubism rotations and local projections."""
import json
import math
import numpy as np

from skeleton import CONTROL, MOTIONS, PARENT, ROOT, REST, FINGER_CHAIN, FINGER_CONTROLS, pose, projection

def main():
    out=ROOT/'parts'
    keys=[]
    all_poses=[]
    finger_poses={-1:[],1:[]}
    finger_min_plane=1.
    bone_errors=[]
    min_plane=1.
    # Keep the motion boundary at the exact shared neutral key.
    for i,(name,duration) in enumerate(MOTIONS):
        divisions=math.ceil(duration*(60 if name=='wave' else 30))
        for j in range(int(i>0),divisions+1):
            t=duration*j/divisions
            xyz,basis=pose(name,t)
            for node,parent in PARENT.items():
                if parent and node!='Pelvis':
                    bone_errors.append(abs(np.linalg.norm(xyz[node]-xyz[parent])
                                           -np.linalg.norm(REST[node]-REST[parent])))
            min_plane=min(min_plane,min(np.linalg.det(b[:2,:2]) for b in basis.values()))
            keys.append(i+j/divisions)
            forms=projection(xyz,basis)
            for bone,form in forms.items():
                form.append(float(np.clip((-basis[bone][2,1]-.16)/.65,0,1)) if bone=='Head' else 0)
            all_poses.append(forms)
            for direction in (-1,1):
                xyz2,basis2=pose(name,t,finger_controls=dict.fromkeys(FINGER_CONTROLS,direction))
                projected=projection(xyz2,basis2)
                finger_min_plane=min(finger_min_plane,min(np.linalg.det(basis2[b][:2,:2]) for b in FINGER_CHAIN))
                finger_poses[direction].append(projected)
    assert max(bone_errors)<1e-6
    assert min_plane>.1
    assert finger_min_plane>.12,finger_min_plane
    (out/'key-values.tsv').write_text('\t'.join(f'{key:.9f}' for key in keys)+'\n')
    with (out/'bone-forms.tsv').open('w') as file:
        for node,parent in PARENT.items():
            file.write(f'{node}\t{parent}\t')
            values=[f'{value:.8f}' for body in all_poses for value in body[node]]
            file.write('\t'.join(values)+'\n')
    labels={'Thumb':'親指','Index':'人差し指','Middle':'中指','Ring':'薬指','Little':'小指'}
    with (out/'finger-forms.tsv').open('w') as file:
        for bone,(side,finger) in FINGER_CHAIN.items():
            label=('右' if side=='R' else '左')+labels[finger]+'の屈伸'
            values=[f'{value:.8f}' for direction in (-1,1) for body in finger_poses[direction]
                    for value in (*body[bone],0)]
            file.write('\t'.join([bone,FINGER_CONTROLS[side,finger],label,*values])+'\n')
    (ROOT/'verification/geometry.json').write_text(json.dumps({
        'node_count':len(PARENT),'key_count':len(keys),'max_bone_length_error_px':max(bone_errors),
        'min_projected_plane_determinant':min_plane,
        'min_finger_plane_determinant_at_extremes':finger_min_plane,
        'stance_xyz':{node:r.tolist() for node,r in REST.items()},
        'motion_durations':dict(MOTIONS),'parameter':CONTROL},indent=2)+'\n')

if __name__=='__main__':
    main()
