from render import *
q,L,h,p,t=load_scene()
def steps(x):
    a=x[::2]
    d=a-np.roll(a,1,0)
    return [float(norm(d).max()),float(norm(d-np.roll(d,1,0)).max())]
result=dict(bones=steps(q),surface=steps(h),points=int(visible.sum()*9),
            projection=float(norm((transform(R[:,:2],q[::180])-uv)[visible]).max()))
assert np.all(np.array(result['bones'])<=[2.624954,.081928])
assert np.all(np.array(result['surface'])<=[2.73298,1.78161])
assert result['projection']<.001
original=ribbon_data()
err=[]
for k,j in zip(*np.where(visible)):
    i=k*180
    v=h[i,j,:,::2].transpose(1,0,2)@R[k,:2].T
    err.append([45*k,names[j],norm(v-edge[k,j]).max(),norm(q[i,j]@R[k,:2].T-uv[k,j]).max()])
write('projection.csv',[['angle','lock','outline_including_ink','axis']]+err)
result['outline_with_ink']=max(r[2] for r in err)
assert result['outline_with_ink']<.626
checks=[['mode','angle','length_error','spine_error','root_seam','socket_error']]
contact=[['mode','lock','other','frames_of_1440']]
for mode,g in [('normal',np.zeros(N)),('lift',((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4)]:
    ax,lr=motion(q,h,t,g)
    angles=rot(yaw,g*pitch)
    counts=np.zeros((21,23),int)
    for i,m in enumerate(angles):
        a=q[i].copy();a[9]=ax[i]
        r=h[i].copy();r[9]=lr[i]
        s=sockets(r,m)
        errors=[abs(norm(np.diff(a,axis=1))-L).max(),norm(spine(a)-r[:,:,1]).max(),norm(s[:,-1]-r[:,0]).max(),norm(s[:,0,1]-skin[socket].mean(1)).max()]
        assert max(errors)<1e-6
        checks.append([mode,yaw[i],*errors])
        for j,b in panels(r,i,m,p):assert np.array_equal(b[0],r[j,0])
        counts+=hits([sheet(row) for row in r],skin,body(48*g[i])@m)[:,:,0]>=0
    for j,k in zip(*np.where(counts)):
        contact.append([mode,names[j],(names+['skin','coat'])[k],counts[j,k]])
    result[mode]=dict(primary_skin_pairs=int((counts[:,21]>0).sum()),primary_coat_pairs=int((counts[:,22]>0).sum()),between_pairs=int((np.triu(counts[:,:21],1)>0).sum()))
write('alignment.csv',checks)
write('contacts.csv',contact)
write('anchors.csv',[['lock','triangle']]+list(zip(names,socket)))
result['max_errors']=dict(zip(checks[0][2:],np.array([r[2:] for r in checks[1:]]).max(0)))
print(result)
Path('report.json').write_text(json.dumps(result,indent=2)+'\n')
