from preview import *
from audit import fade
D=Path('scratch')
# Even and odd banks take turns at the 15-degree anchors. Order is
# reassigned only within a zero-opacity interval of the inactive bank.
u=np.arange(721)
a=(u//30)*30
b=a+30
def curve(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
for s in range(3):
    old=read(D/'old',s)
    spec=[]
    with open(D/f'mesh{s}.bin','wb') as f:
        for bank in range(2):
            for n,(color,v) in old.items():
                z=v[:,0]
                za,zb=z[a%720],z[b%720]
                left=(a//30)%2==bank
                depth=np.where(left,za,zb)
                phase=np.where(left,u-a,b-u)
                # The lower layer stays solid throughout the higher layer's fade.
                higher=np.where(left,za>=zb,zb>za)
                opacity=np.where(higher,curve((27-phase)/24),curve((28-phase)/2))
                strength=fade(n,u/2)
                opacity*=strength
                # No second tint at partial occlusion of the fringe.
                if n.startswith('F'):
                    opacity=np.where(higher | (strength==1),opacity,opacity*(1-curve((phase-3)/24)*(1-strength)/np.maximum(1e-6,1-strength*curve((phase-3)/24))))
                assert opacity.min()>=-1e-6 and opacity.max()<=1.000001
                out=np.column_stack([depth,opacity.clip(0,1),v[:,1:]]).astype('>f4')
                out.tofile(f)
                spec.append(f"{n}{'Alt' if bank else ''}\t{color}\t{(v.shape[1]-1)//6}\n")
    (D/'spec.tsv').write_text(''.join(spec))
