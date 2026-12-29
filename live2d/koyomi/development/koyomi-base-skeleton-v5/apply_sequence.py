"""Offline 60 Hz sequence adapter. Sparse joint dictionaries use zero for omitted axes."""
from sequence import *
def convert(data):
    if data['fps']!=60:raise ValueError('60 Hz required')
    arrays=data['degrees']
    size=int(data['count'])
    if size<3 or not arrays:raise ValueError('need at least three frames')
    if any(k not in names or V(v).shape!=(size,len(N[k]['axes'])) for k,v in arrays.items()):
        raise ValueError('invalid joint or shape')
    d=V(data.get('translation',np.zeros((size,3))))
    if d.shape!=(size,3) or not np.isfinite(d).all():raise ValueError('invalid translation')
    x=pack({k:V(v) for k,v in arrays.items()})
    y,stats=correct_path(x,n=4)
    if audit_path(y,True,8)[1]:y,stats=correct_path(x,n=8)
    return export(y,d)
def export(y,d):
    return dict(fps=60,count=len(y),translation=d.tolist(),
                degrees={k:q.tolist() for k,q in unpack(y).items() if q.any()})
if __name__=='__main__':
    json.dump(convert(json.loads(Path(sys.argv[1]).read_text())),sys.stdout,allow_nan=False)
