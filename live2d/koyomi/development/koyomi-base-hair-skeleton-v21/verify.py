from model import *
def steps(x):
    a=x[::2];d=a-np.roll(a,1,0)
    return [float(norm(d).max()),float(norm(d-np.roll(d,1,0)).max())]
result={}
checks=[['mode','angle','length_error','spine_error','root_seam','socket_error','min_area_ratio','skin','cloth','between','aux_skin','aux_coat']]
contact=[['mode','angle','lock','other']]
import sys
for mode,g in [('normal',np.zeros(N)),('lift',((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4),('full',np.ones(N))]:
    if len(sys.argv)>1 and mode!=sys.argv[1]:continue
    q,L,h,p,angles=model(g)
    if mode=='normal':
        result.update(bones=steps(q),surface=steps(h),points=int(visible.sum()*9),
                      projection=float(norm((transform(R[:,:2],q[::180])-uv)[visible]).max()))
        err=[]
        for k,j in zip(*np.where(visible)):
            i=k*180
            v=h[i,j,:,::2].transpose(1,0,2)@R[k,:2].T
            err.append([45*k,names[j],norm(v-edge[k,j]).max(),norm(q[i,j]@R[k,:2].T-uv[k,j]).max()])
        write('projection.csv',[['angle','lock','outline_including_ink','axis']]+err)
        result['outline_with_ink']=max(r[2] for r in err)
        print(result,flush=True)
    for i,m in enumerate(angles):
        a=q[i];r=h[i]
        s=sockets(r,m)
        errors=[abs(norm(np.diff(a,axis=1))-L).max(),norm(spine(a)-r[:,:,1]).max(),norm(s[:,-1]-r[:,0]).max(),norm(s[:,0,1]-skin[socket].mean(1)).max()]
        assert max(errors)<1e-6
        mesh,ratio=bundles(r,i,m,p)
        coat=body(48*g[i])@m
        z=hits(mesh,skin,coat)[:,:,0]>=0
        z[:,21]=hits([sheet(row) for row in r],skin,coat)[:,21,0]>=0
        for j,k in np.argwhere(np.triu(z,1)):
            contact.append([mode,yaw[i],names[j],(names+['skin','coat'])[k]])
        aux=[np.empty((0,3,3)) for _ in names]
        for j,b in panels(r,i,m,p):aux[j]=np.concatenate([aux[j],sheet(b)])
        auxhit=hits(aux,skin,coat)[:,21:,0]>=0
        checks.append([mode,yaw[i],*errors,ratio.min(),*z[:,21:].sum(0),np.triu(z[:,:21],1).sum(),*auxhit.sum(0)])
    vals=np.array([r[2:] for r in checks[-N:]])
    result[mode]=dict(max_errors=vals[:,:4].max(0).tolist(),min_area=vals[:,4].min(),contacts=vals[:,5:].sum(0).tolist())
    print(mode,result[mode],flush=True)
    write(mode+"-alignment.csv",checks);write(mode+"-contacts.csv",contact)
    Path(mode+"-report.json").write_text(json.dumps(result,indent=2)+'\n')
write('anchors.csv',[['lock','triangle']]+list(zip(names,socket)))
