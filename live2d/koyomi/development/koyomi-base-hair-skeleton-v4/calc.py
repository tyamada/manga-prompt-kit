from surface import *
import tempfile,sys
dest=Path(sys.argv[1])
for k,*args in trials():
    x,s,b,r,w=simulate(*args)
    l=norm(np.diff(x,axis=2))/norm(np.diff(periodic(grid,args[0]),axis=2))
    np.savez(dest/(k+'.npz'),core=x,stroke=s,band=b,checks=r,before=w,ratio=l)
    print(k,r.min(0),(r[:,3]<0).sum(),*[round(float(norm(np.diff(z,2,axis=0)).max()),4) for z in [x,s,b]],l.min(),l.max(),flush=True)
