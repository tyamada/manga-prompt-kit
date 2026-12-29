from preview import *
from audit import fade
D=Path('scratch')
u=np.arange(721)
a=(u//30)*30
b=a+30
def curve(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def build(s,variant):
    old=read(D/'old',s)
    spec=[]
    with open(D/f'mesh{s}.bin','wb') as f:
        for bank in range(2):
            for n,(color,v) in old.items():
                if 'Root' in n: continue
                if 'Coat' in n and bank:continue
                z=v[:,0]
                za,zb=z[a%720],z[b%720]
                left=(a//30)%2==bank
                depth=np.where(left,za,zb)
                higher=np.where(left,za>=zb,zb>za)
                # Spread neighbouring locks' transitions in time.
                slot=(names.index(n[:-5])*3%5-2)*2 if 'Strip' in n else 0
                if 'Fan' in n:slot=(names.index(n.split('Fan')[0])*3%5-2)*2
                if 'Scalp' not in n:
                    slot=np.choose(variant,[slot,-slot,0,4,-4,np.sign(slot)*4,slot/2,-slot/2,2,-2])
                half=7 if 'Scalp' not in n else 8
                mid=15+slot
                phase=u-a
                forward=curve((phase-mid+half)/(2*half))
                high=np.where(za>=zb,1-forward,forward)
                low=np.where(left,curve((mid+half+2-phase)/2),curve((phase-mid+half+2)/2))
                strength=fade(n,u/2)
                opacity=strength*np.where(higher,high,low)
                if n.startswith('F'):
                    opacity=np.where(higher|(strength==1),opacity,opacity*(1-high)/np.maximum(1e-7,1-strength*high))
                if 'Coat' in n:opacity[:]=1
                if 'Fan' in n:
                    k=extras[int(n.split('Fan')[1])][0]
                    opacity*=np.abs((u-90*k+360)%720-360)<=90
                if 'Strip' in n:
                    root=old[n[:-5]+'Root'][1]
                    assert np.array_equal(root[:,-6:],v[:,1:7])
                    v=np.column_stack([v[:,0],root[:,1:-6],v[:,1:]])
                assert opacity.min()>=-1e-6 and opacity.max()<=1.000001
                out=np.column_stack([depth,opacity.clip(0,1),v[:,1:]]).astype('>f4')
                out.tofile(f)
                spec.append(f"{n}{'Alt' if bank else ''}\t{color}\t{(v.shape[1]-1)//6}\n")
    (D/'spec.tsv').write_text(''.join(spec))
