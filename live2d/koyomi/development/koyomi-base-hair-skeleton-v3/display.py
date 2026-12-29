"""Optional art-space guide for an upright turn. Does not feed back into physics."""
from motion import *
def guide(angle,points,residual):
    # Cyclic cubic spline with continuous first and second derivatives.
    eye=np.eye(8)
    slope=np.linalg.solve(4*eye+np.roll(eye,1,0)+np.roll(eye,-1,0),
                          3*(np.roll(residual,-1,0)-np.roll(residual,1,0)).reshape(8,-1)).reshape(residual.shape)
    u=angle/45
    i=np.floor(u).astype(int)%8
    j=(i+1)%8
    t=(u-np.floor(u))[:,None,None,None]
    offset=residual[i]+t*(1-t)**2*slope[i]-t*t*(1-t)*slope[j]+t*t*(3-2*t)*(residual[j]-residual[i])
    return points[...,:2]+offset
if __name__=='__main__':
    data=np.load('skeleton.npz')
    a=np.arange(721)*.5
    xyz=np.einsum('nij,nklj->nkli',rotation(a),spline(data['points'],a))
    line=guide(a,xyz,data['artResidual'])
    assert np.nanmax(length(line[:-1:90]-uv))<1e-8
    assert np.allclose(line[0],line[-1])
    print('guide step and second diff',*[length(np.diff(line,j,axis=0)).max() for j in (1,2)])
    import base64
    blob=base64.b64encode(np.rint(line[::2]*16).astype('<i2').tobytes()).decode()
    Path('guide.js').write_text('const guideData="'+blob+'";\n')
