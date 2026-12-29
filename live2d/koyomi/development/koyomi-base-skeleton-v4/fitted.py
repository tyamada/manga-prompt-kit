from cloth import *
from cloth import garment as initial
def garment(p,r):
    # Work in pelvic coordinates so rigid rotations do not change the hem.
    m=r['Pelvis']; inv=m.transpose(0,2,1)
    q={k:dot(inv,v-p['Pelvis']) for k,v in p.items()}
    local={k:inv@v for k,v in r.items()}
    pieces=initial(q,local,True)
    for side in ['.R','.L']:
        hip,knee='Hip'+side,'Knee'+side
        # Constant angular speed across the bend avoids singular linear blends.
        relative=r[hip].transpose(0,2,1)@r[knee]
        angle=np.degrees(np.arctan2(relative[:,2,1],relative[:,1,1]))
        for j in range(8,25):
            u=j/16
            a=local[hip];b=local[knee]
            t=np.clip((u-.6)/.8,0,1)
            before=polar((1-t)*a+t*b)
            after=a@rot([1,0,0],angle*(u-.5))
            v=pieces['pants'+side][:,j]
            c=v.mean(1,keepdims=True)
            v[:]=c+(v-c)@before@after.transpose(0,2,1)
    return {k:v@inv[:,None]+p['Pelvis'][:,None,None] for k,v in pieces.items()}
