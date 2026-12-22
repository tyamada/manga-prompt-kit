"""Fit the bow arm chain to the annotated 45° and profile illustration."""
import json

import numpy as np

from compare_art_arms import OUT, POINTS, joints, project
from skeleton import ROOT, REST, pose

BONES=('UpperArm','Forearm','Palm','Digits')
LIMITS=((24,17,28),(32,20,30),(26,20,28),(18,7,21))
CHANNELS={bone+side+'.'+axis:limit
          for side in 'RL' for bone,limits in zip(BONES,LIMITS)
          for axis,limit in zip('xyz',limits)}
MAXIMUM=np.array(list(CHANNELS.values()))
POINT_WEIGHT=dict(zip(POINTS,(.35,.77,1.7,1.35,1.5)))


def fits(t,records):
    def residual(values):
        xyz,basis=pose('bow',t,arm_fit=dict(zip(CHANNELS,values)))
        errors=[]
        for row in records:
            yaw=row['yaw']
            anchor=np.asarray(row['hip'])
            scale=(row['floor']-anchor[1])/(REST['Root'][1]-xyz['Pelvis'][1])
            for side in 'RL':
                art=row.get(side,{})
                if not art:
                    continue
                rig=joints(xyz,basis,side)
                comparison={k:project(xyz1-xyz['Pelvis'],yaw)*scale+anchor
                            for k,xyz1 in rig.items()}
                for joint,source in art.items():
                    d=comparison[joint]-source
                    # The landmarks are drawn, and shoulder and elbow height
                    # cannot be reached independently of the fixed torso.
                    errors.extend(d*[1,.56]*POINT_WEIGHT[joint]/20)
                for a,b in zip(POINTS,POINTS[1:]):
                    if a in art and b in art:
                        target=np.subtract(art[b],art[a],dtype=float)
                        v=comparison[b]-comparison[a]
                        errors.extend((v/np.linalg.norm(v)-target/np.linalg.norm(target))*.43)
        # The illustration hides the far arm in profile. Use a deep-pose
        # depth close to the visible arm, while using its own 45° landmarks.
        for node in ('Forearm','Palm','MiddleProximal'):
            errors.append((xyz[node+'L'][2]-xyz[node+'R'][2])/54)
        for node in ('Palm','MiddleProximal'):
            gap=xyz[node+'L'][0]-xyz[node+'R'][0]
            errors.append(max(0.,80-gap)/32)
        for name,matrix in basis.items():
            if name.endswith(('R','L')) and any(name.startswith(b) for b in ('UpperArm','Forearm','Palm')):
                errors.append(max(0.,.52-np.linalg.det(matrix[:2,:2]))*4)
        return np.r_[errors,values/MAXIMUM*.20]
    current=np.zeros(len(CHANNELS))
    for _ in range(20):
        old=residual(current)
        jac=np.column_stack([(residual(current+e*.04)-old)/.04 for e in np.eye(len(current))])
        step=np.linalg.lstsq(jac,-old,rcond=None)[0]
        next_values=[current]+[np.clip(current+step*amount,-MAXIMUM,MAXIMUM)
                                for amount in (1,.5,.25,.125)]
        chosen=min(next_values,key=lambda a:np.linalg.norm(residual(a)))
        if np.linalg.norm(current-chosen)<.0005:
            break
        current=chosen
    return np.round(current,5).tolist()


def main():
    rows=json.loads((OUT/'landmarks.json').read_text())['poses']
    shallow=fits(.82,[row for row in rows if row['time']==.82])
    deep=fits(1.50,[row for row in rows if row['time']==1.50])
    neutral=[0.]*len(CHANNELS)
    keys=[(0,neutral),(.25,neutral),(.82,shallow),(1.50,deep),(2.11,deep),(2.85,shallow),(3.48,neutral),(3.78,neutral)]
    (ROOT/'art/bow-arm-fit.json').write_text(json.dumps({'channels':list(CHANNELS),'keys':keys},indent=2)+'\n')


if __name__=='__main__':
    main()
