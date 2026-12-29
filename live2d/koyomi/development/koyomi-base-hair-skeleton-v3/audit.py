from motion import *
import csv
def paths(fps):
    t=np.arange(0,6+0.5/fps,1/fps)
    yield 'turn',t,60*t,0*t
    def step(a,b):
        z=np.clip((t-a)/(b-a),0,1)
        return z**3*(10-15*z+6*z*z)
    yield 'reverse',t,72*(step(.25,1)-2*step(1,1.82)+2*step(1.82,2.6)-step(2.6,3.2)),0*t
    yield 'bow',t,48*(step(.2,1)-2*step(1,2.25)+step(2.25,3.6)),42*step(.2,1)-77*step(1,2.25)+35*step(2.25,3.6)
    yield 'brake',t,58*(step(.35,.75)-2*step(.75,1.35)+step(1.35,1.8)),32*(step(.5,1)-step(1,1.5))
def stats(x):
    return [float(length(np.diff(x,n,axis=0)).max()) for n in (1,2)]
def main():
    base,raw,grid=design()
    local=spline(grid,np.arange(721)*.5)
    print('motion',stats(local))
    lengths=length(np.diff(local,axis=2))
    print('ratios',np.max(lengths.max(0)/lengths.min(0)),np.max(lengths.sum(2).max(0)/lengths.sum(2).min(0)))
    result={}
    clips={}
    rows=[['clip','time','yaw','pitch','before_shoulder','head','shoulder','pair','max_lag_deg']]
    residual=np.nan_to_num(uv-project(grid[::15]))
    for name,t,y,p in paths(120):
        x,b,c,lag=run(grid,y,p)
        assert np.isfinite(x).all() and c.min()>.5
        assert np.max(length(x[:,:,0]-np.einsum('nij,kj->nki',rotation(y,p),base[:,0])))<1e-6
        assert stats(x)[1]<1
        if name!='turn':assert abs(lag[-1]).max()<1e-5
        inertial=np.einsum('nij,nklj->nkli',rotation(y,p),spline(grid,y))
        delta=length(x-inertial)
        result[name]=dict(minGap=c.min(0).tolist(),beforeMin=b.min(0).tolist(),beforeCount=(b<0).sum(0).tolist(),afterCount=(c<0).sum(0).tolist(),stepAndSecondDifference=stats(x),maxLag=float(abs(lag).max()),maxTip=float(delta[:,:,-1].max()),lastTip=float(delta[-1,:,-1].max()))
        ratio=length(np.diff(x,axis=2))/length(np.diff(inertial,axis=2))
        result[name]['segmentChange']=float(abs(ratio-1).max())
        print(name,result[name]['segmentChange'],result[name]['minGap'],stats(x),result[name]['maxTip'])
        for i in range(len(t)):
            rows.append([name,*np.round([t[i],y[i],p[i],b[i,1],*c[i],abs(lag[i]).max()],6)])
        clips[name]=dict(frames=np.rint(x[::2]*16).astype('<i2'),data=np.round(np.column_stack([y,p,b[:,1],c,abs(lag).max((1,2))])[::2],3).tolist())
    with (here/'frames.csv').open('w') as f:csv.writer(f,lineterminator='\n').writerows(rows)
    np.savez_compressed(here/'skeleton.npz',yaw=np.arange(0,360,3),points=grid,ids=names,artResidual=residual,visible=np.isfinite(uv[:,:,0,0]))
    errors=length(project(grid[::15])-uv)
    result['turnLocal']=stats(local)
    result['meanProjection']=float(np.nanmean(errors))
    result['maxProjection']=float(np.nanmax(errors))
    result['maxSegmentRatio']=float(np.max(lengths.max(0)/lengths.min(0)))
    result['maxLockRatio']=float(np.max(lengths.sum(2).max(0)/lengths.sum(2).min(0)))
    (here/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    import base64
    for clip in clips.values():clip['frames']=base64.b64encode(clip['frames'].tobytes()).decode()
    (here/'clips.js').write_text('const [palette,clips]='+json.dumps([palette,clips],separators=(',',':'))+';\n')
if __name__=='__main__':main()
