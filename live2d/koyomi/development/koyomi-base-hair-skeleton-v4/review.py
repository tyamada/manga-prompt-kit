from surface import *
import csv,sys,base64
folderpath=Path(sys.argv[1])
so=folder.name+'/layers.so'
subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC','layers.cpp','-o',so],check=True)
layers=ct.CDLL(so).layers
layers.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p]
layers.restype=None
report={}
rows=[['test','time','yaw','pitch','right','left','head','coreShoulder','corePair','edgeBefore','edgeAfter','overlapPixels','depthBefore','depthAfter','depthMin','maxZChange']]
data={'visible':visible.tolist()}
def encode(x):
    return base64.b64encode(np.rint(x*16).astype('<i2').tobytes()).decode()
def diff(x):return [float(norm(np.diff(x,i,axis=0)).max()) for i in (1,2)]
for k,y,p,a,c in trials():
    f=np.load(folderpath/(k+'.npz'))
    x,s,b,r,w=[f[n] for n in ['core','stroke','band','checks','before']]
    assert np.isfinite(b).all() and abs(b).max()<318 and b.flags.c_contiguous
    zz=np.zeros((len(x),5))
    layers(len(b),b.ctypes.data,zz.ctypes.data)
    assert zz[:,2].sum()==0 and r[:,[0,1,2,4]].min()>.5
    assert np.max(abs(f['ratio']-1))<.006
    if k=='turn':
        data['exact']=dict(b=encode(b[:-1:90]),x=encode(x[:-1:90]),s=encode(s[:-1:90]))
        local=transform(rot(y).transpose(0,2,1),x)
        coreErr=norm(x[::90][:-1,...,:2]-uv)
        err=norm(s[::90][:-1,...,:2]-uv)
        bound=norm(b[::90][:-1,...,:2]-edge)
        assert np.nanmax(err)<1e-5 and np.nanmax(bound)<1e-5
        assert np.allclose(b[0],b[-1]) and np.allclose(x[0],x[-1])
        report['fit']=dict(local=diff(local),mean=float(np.nanmean(coreErr)),peak=float(np.nanmax(coreErr)),skinPeak=float(np.nanmax(err)),outlinePeak=float(np.nanmax(bound)))
        with open('fit.csv','w') as g:
            writer=csv.writer(g,lineterminator='\n')
            writer.writerow(['yaw','strand','point','coreError','strokeError'])
            for i,j,l in np.argwhere(np.isfinite(err)):writer.writerow([i*45,names[j],l,round(coreErr[i,j,l],5),round(err[i,j,l],6)])
    report[k]=dict(minima=r.min(0).tolist(),shoulderBefore=int(sum(r[:,3]<0)),shoulderAfter=int(sum(r[:,4]<0)),depthBefore=int(zz[:,1].sum()),depthAfter=int(zz[:,2].sum()),maxDepthMove=float(zz[:,4].max()),core=diff(x),width=diff(b),stretch=float(abs(f['ratio']-1).max()))
    print(k,report.get('fit') if k=='turn' else '',report[k]['depthBefore'],report[k]['maxDepthMove'],flush=True)
    values=np.column_stack([y,p,a,c,r,zz])
    for i,row in enumerate(values):rows.append([k,round(i/120,6),*np.round(row,5)])
    # Preview decimation only. Keep 120Hz full meshes reproducible from source.
    data[k]=dict(b=encode(b[::4]),x=encode(x[::4]),s=encode(s[::4]),v=values[::4].round(3).tolist())
with open('checks.csv','w') as g:csv.writer(g,lineterminator='\n').writerows(rows)
Path('report.json').write_text(json.dumps(report,indent=2)+'\n')
Path('play.js').write_text('const [colors,clips]='+json.dumps([palette,data],separators=(',',':'))+';\n')
