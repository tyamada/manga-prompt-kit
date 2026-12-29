from test import *
import csv,base64
def save(path,rows):
    with open(path,'w') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def encode(x):return base64.b64encode(np.rint(x*32).astype('<i2').tobytes()).decode()
def summary():
    pts=space(keys[::stride,...,0],keys[::stride,...,1]/140)
    pixels=transform(R,pts)
    e=norm(pixels[:,:,:,:2]-uv)
    assert e[6,13,0]<.001 and e[7,18,7]<.001 and np.isfinite(e).sum()==1179
    rows=[['angle','id','node','original_x','original_y','physical_x','physical_y','depth','error_px']]
    for i,j,l in np.argwhere(np.isfinite(e)):
        cam=measure['cameras'][str(i*45).zfill(3)]
        o=np.array([cam['cx'],cam['top']+115])
        rows.append([i*45,names[j],l,*np.round(o+uv[i,j,l]*[1,-1],4),*np.round(o+pixels[i,j,l,:2]*[1,-1],4),round(pixels[i,j,l,2],5),round(e[i,j,l],5)])
    save('positions.csv',rows)
    stats=dict(mean=float(np.nanmean(e)),peak=max(rows[1:],key=lambda r:r[-1]),over50=int((e>=50).sum()),B1=e[6,13].tolist(),B1mean=float(e[6,13].mean()),B6=e[7,18].tolist(),B6mean=float(e[7,18].mean()),excludingRoot=float(np.nanmean(e[:,:,1:])))
    report=dict(fit=stats)
    print(stats)
    rows=[['trial','time','yaw','pitch','R','L','initialSelfPairs','clothBefore','clothAfter','layerClearance','transverseOrder','rowDescent','maxCompression']]
    play={}
    lengths=[['test','strand','min_px','max_px','mean_px','max_over_min','max_step','max_second']]
    for k,y,p,r,l,v in tests():
        d=np.load(k+'.npz')
        raw,b,c,f,z=[d[n] for n in ['raw','before','after','f','cert']]
        assert np.isfinite(z).all() and z.min()>0 and np.all(c[:,:,0]==0) and c[:,:,2].min()>2.99
        h,a,w=stations(y,p)
        a=d['a']
        u=xyz(h,a)
        u[...,1]-=np.minimum(u[...,1],0)*f[:,:,None]

        if k=='turn':
            np.testing.assert_allclose(u[::90][:-1],pts,atol=1e-6)
            np.testing.assert_allclose(u[0],u[-1],atol=1e-6)
        else:assert np.max(norm(u[-1]-u[0]))<.01
        assert np.all(w/(2*section(subdiv(h,33)))<.99)
        s=np.column_stack([y,p,r,l,raw.sum(1),b[:,:,0].sum(1),c[:,:,0].sum(1),z.min(1),f.max(1)])
        for i,line in enumerate(s):rows.append([k,round(i/120,6),*line.round(6)])
        total=norm(np.diff(u,axis=2)).sum(2)
        report[k]=dict(selfFrames=int((s[:,4]>0).sum()),selfAfter=0,clothFrames=int((s[:,5]>0).sum()),clothAfter=int((s[:,6]>0).sum()),minLayer=float(s[:,7].min()),minOrder=float(s[:,8].min()),minDescent=float(s[:,9].min()),peakCompression=float(f.max()),maxMove=float(norm(np.diff(u,axis=0)).max()),maxSecond=float(norm(np.diff(u,2,axis=0)).max()),maxLengthRatio=float(np.max(total.max(0)/total.min(0))))
        print(k,report[k]['maxLengthRatio'])
        for j,name in enumerate(names):
            m=total[:,j]
            lengths.append([k,name,*np.round([m.min(),m.max(),m.mean(),m.max()/m.min(),norm(np.diff(u[:,j],axis=0)).max(),norm(np.diff(u[:,j],2,axis=0)).max()],6)])
        idx=np.arange(0,721,4)
        # Keep all eight turn keys precisely even at odd half-frame times.
        if k=='turn':idx=np.union1d(idx,np.arange(0,721,90))
        mat=rot(y,p)
        cloth=np.array([np.concatenate([q.reshape(-1,3) for q in clothes(i/120,r[i],l[i],v[i])]) for i in idx])
        play[k]=dict(length=total[idx].round(3).tolist(),span=np.stack([total.min(0),total.max(0)],axis=1).round(3).tolist(),t=idx.tolist(),value=s[idx].round(5).tolist(),h=encode(h[idx]),az=encode(np.rad2deg(a[idx])),w=encode(w[idx]),f=encode(f[idx]*1000),cloth=encode(cloth))
    save('lengths.csv',lengths)
    save('frames.csv',rows)
    Path('report.json').write_text(json.dumps(report,indent=2,allow_nan=False,default=int)+'\n')
    payload=[palette,play,radius.ravel().tolist(),height.ravel().tolist(),measure['cameras'],measure['curves'],np.nan_to_num(e).round(4).tolist()]
    Path('viewer.js').write_text('const [palette,clips,rad,cap,cameras,original,errors]='+json.dumps(payload,separators=(',',':'))+';\n')
if __name__=='__main__':summary()
