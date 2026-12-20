from render import *
import json
out=Path(__file__).resolve().parents[1]
def load(folder):
    m=json.loads((folder/'runtime/motions/Sequence.motion3.json').read_text('utf8'))
    return {c['Id'][5:]:np.array(c['Segments'][1::3]) for c in m['Curves']}
a=load(out.parent/'3d-bone-v1')
b=load(out)
assert len(set(b)-set(a))==8
assert np.all((b['BowHand']==0)|(b['BowHand']>=.5))
assert np.array_equal(b['BowHand']>0,a['Bow']>=.16)
def batch(src,frames):
    return render(list(src),np.stack(list(src.values()),axis=1)[frames])
for f in [0,15,96,105,189,198,278,287,389,398,494,504,566]:
    assert all(a[k][f]==b[k][f] for k in a)
assert all(np.array_equal(a[k],b[k]) for k in a if 'Bow' in k or 'Waist' in k)
ids=[0,33,45,51,54,61,70,119,130,140,155,240,262,330,430,517]
frames=batch(b,ids)
old=out.parent/'3d-bone-v1/runtime'
np.savetxt(w/'old.csv',np.stack(list(a.values()),axis=1)[:1],delimiter=',',fmt='%.7g')
oldraw=sp.check_output(java+['RenderComparison',str(old/'nagi-3d-bone-v1.moc3'),str(old/'texture_0.png'),str(w/'old.csv'),','.join('Param'+k for k in a)])
delta=abs(np.frombuffer(oldraw,np.uint8).astype(int)-frames[0].flatten())
assert delta.max()==0
print('rest',np.sum(delta.reshape(-1,3).max(1)>0),delta.max())
Image.fromarray(np.vstack([np.hstack(row[:,222:625,48:472]) for row in np.split(frames,4)])).resize((1100,1046)).save(out/'preview/arms.png')
print('changed',sum(not np.array_equal(a[k],b[k]) for k in a))
# Approximate joint pivots in the chest's local plane, before sleeve warps.
with (out.parent/'psd-arm-fold/preview/frame-audit/arms/ray-fit/motion.csv').open(encoding='utf-8-sig') as f:
    import csv
    xyz=np.array([r[6:9] for r in list(csv.reader(f))[1:]],float).reshape(567,2,5,3)
def distances(src):
    result=[]
    for i,side in enumerate('RL'):
        def get(k):return src[k+side]
        sign=2*i-1
        u=(19*sign+123j)*(1-.4*abs(get('Upper'))+.024*src.get('HumerusFit'+side,0))*np.exp(1j*np.deg2rad(get('Arm')))
        v=(25*sign+130j)*(1-.78*abs(get('Depth'))+.024*src.get('RadiusFit'+side,0))*np.exp(1j*np.deg2rad(get('Arm')+get('Elbow')))
        p=xyz[:,i,:,0]+1j*xyz[:,i,:,1]
        result.extend([abs(p[:,1]-p[:,0]-u),abs(p[:,2]-p[:,0]-u-v)])
    return np.array(result).T
lengths=np.linalg.norm(np.diff(xyz,axis=2),axis=-1)
assert np.allclose(lengths[:,:,:3],[125.5435,134.3933,39.9495],atol=.00003,rtol=0)
with (out.parent/'psd-arm-fold/preview/frame-audit/arms/ray-fit/segments.csv').open(encoding='utf-8-sig') as f:
    seg=np.array([r[6:10] for r in list(csv.reader(f))[1:]],float).reshape(567,2,14,4)
middle=np.concatenate([xyz[:,:,3:4],seg[:,:,5:8,1:]],axis=2)
assert np.allclose(np.linalg.norm(np.diff(middle,axis=2),axis=-1).sum(-1),40.2172,atol=.00003,rtol=0)
assert np.all(seg[:,:,:,0]==seg[0,0,:,0])
assert np.allclose(xyz[0],xyz[-1])
print('3D lengths',lengths.min((0,1)),lengths.max((0,1)))
before,after=map(distances,[a,b])
print('local error',before.mean(0),after.mean(0))
np.savetxt(out/'preview/pivots.csv',np.column_stack([np.arange(567),before,after]),delimiter=',',fmt=['%d']+['%.4f']*8,comments='',header='F,old_elbow_R,old_wrist_R,old_elbow_L,old_wrist_L,elbow_R,wrist_R,elbow_L,wrist_L')
