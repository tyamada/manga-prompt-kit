"""Read one joint-angle dictionary from JSON and emit a validated v4 pose."""
from guard import *

def apply(spec):
    request={k:np.zeros((1,len(N[k]['axes']))) for k in names}
    for k,a in spec.items():
        if k not in request or V(a).shape!=(len(N[k]['axes']),):
            raise ValueError('unknown joint or wrong axis count: '+k)
        request[k][0]=a
    x=pack(request)
    y=solve(x)
    out=unpack(y)
    p,r=fk(out)
    m,bad=inspect(y)
    if bad:raise RuntimeError(list(bad))
    return {'degrees':{k:a[0].tolist() for k,a in out.items()},
            'changed':[k for k in out if not np.array_equal(out[k],request[k])],
            'xyz':{k:a[0].tolist() for k,a in p.items()},
            'metrics':{k:float(min(v[0],5) if k=='cloth' else v[0]) for k,v in m.items()},
            'rings':{k:v[0].tolist() for k,v in garment(p,r).items()}}
if __name__=='__main__':
    json.dump(apply(json.loads(Path(sys.argv[1]).read_text())),sys.stdout,allow_nan=False)
