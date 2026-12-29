from base import *
def forbidden(a,b):
    a=np.ascontiguousarray(a,dtype='d')
    b=np.ascontiguousarray(b,dtype='d')
    out=np.empty((max(8192,min(len(a)*len(b),131072)),2))
    n=lib.intervals(ptr(a),len(a),ptr(b),len(b),ptr(out),len(out))
    assert n>=0
    return out[:n].copy()
def span(a,b):
    z=forbidden(a,b)
    if not len(z):return [500.,-500.]
    return [z[:,0].min(),z[:,1].max()]
