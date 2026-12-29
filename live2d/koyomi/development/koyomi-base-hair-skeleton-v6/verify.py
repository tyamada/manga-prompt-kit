from test import *
import csv
# Synthetic positive and negative controls for the 3D intersection test.
base=np.array([[[0.,0,0],[1,0,0],[0,1,0]]])
probe=np.array([[[.2,.2,-1],[.2,.2,1],[.8,.8,.5]]])
assert cuts(base,probe)==1 and cuts(base,probe+[0.,0,4])==0
assert cuts(base,base+.0)==1 and cuts(base,base+[2.,0,0])==0
rows=list(csv.DictReader(open('frames.csv')))
assert len(rows)==4326 and len(list(csv.DictReader(open('positions.csv'))))==1179
for k,y,p,r,l,v in tests():
    frame=np.load(k+'.npz')
    h,a,w=stations(y,p)
    a=frame['a']
    mat=rot(y,p)
    assert np.array_equal(h,frame['h'])
    # Rebuild unsampled intermediate times using a linear half-step between stored states.
    hits=0;low=np.full(3,np.inf)
    for i in range(720):
        def mid(u):return (u[i]+u[i+1])*.5
        b=strip(mid(h),mid(a),mid(w))
        b[...,1]-=np.minimum(b[...,1],0)*mid(frame['f'])[:,None,None]
        low=np.minimum(low,certify(b).min(0))
        c=scene((i+.5)/120,mid(r),mid(l),mid(v),rot(mid(y),mid(p)))
        hits+=int(inspect(b,c)[:,0].sum())
    print(k,hits,low)
    assert low.min()>0 and not hits
print('OK')
