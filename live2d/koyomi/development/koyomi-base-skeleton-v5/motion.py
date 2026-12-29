from pathlib import Path
import sys,ctypes
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'koyomi-base-skeleton-v4'))
from guard import *
import guard
lib=ctypes.CDLL(str(base/'cross.so'))
lib.check.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]
lib.check.restype=None
panels=['shirt','belt','sleeve.R','pants.R','sleeve.L','pants.L']
def crossings(mesh):
    assert list(mesh)==panels and [a.shape[1:3] for a in mesh.values()]==[(n,20) for n in (20,6,8,33,8,33)]
    v=np.ascontiguousarray(np.concatenate(list(mesh.values()),1),dtype=np.float64)
    out=np.zeros((len(v),6,6),np.int32)
    lib.check(v.ctypes.data,len(v),out.ctypes.data)
    return out
def probe(x):
    mesh=garment(*fk(unpack(x)))
    c=crossings(mesh)
    return {k+'/'+l:(int((c[:,i,j]>0).sum()),int(c[:,i,j].max())) for i,k in enumerate(panels) for j,l in enumerate(panels) if c[:,i,j].any()}
