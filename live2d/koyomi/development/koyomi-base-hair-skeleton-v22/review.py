from model import *
import sys
mode=sys.argv[1]
g=dict(normal=np.zeros(N),lift=((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4,full=np.ones(N))[mode]
q,L,h,p=fresh()
m=rot(yaw,g*pitch)
a,r=posed(q,h,g,m,angles20(g,tab))
short_swing(a,r,g)
b,z=solve_motion(q,a,r,L,m,g)
def metrics(x):
    tip=x[:,:,-1]
    step,second=stats21(tip)
    return np.stack([step,second,norm(tip-q[:,:,-1]).max(0)],1)
results=[['lock','old_step','old_second','old_travel','new_step','new_second','new_travel']]
for name,old,new in zip(names,metrics(a),metrics(b)):
    results.append([name,*old,*new])
write(mode+'-tips.csv',results)
print(mode,metrics(a).max(0),metrics(b).max(0),flush=True)
for label,x,d,width in [('v20',a,r,.009),('v22',b,z,.00012)]:
    lib.setWidth(ct.c_double(width))
    patches=attach(q,d,[v.copy() for v in p],angles20(g,tab),g,label=='v20')
    counts=np.zeros((N,21,2),int)
    for i in range(N):
        cut,w=bundles(d[i],i,m[i],patches)
        for j,v in enumerate(cut):
            primary=sheet(d[i,j])
            counts[i,j]=lib.selftest(ptr(primary),len(primary)),lib.selftest(ptr(v),len(v))
    write(mode+'-'+label+'-self.csv',[['angle','primary_before','whole_after']]+[[yaw[i],*[' '.join(np.array(names)[row[:,k]>0]) for k in [0,1]]] for i,row in enumerate(counts)])
    print(label,counts.sum((0,1)),counts.sum(0).T,flush=True)
