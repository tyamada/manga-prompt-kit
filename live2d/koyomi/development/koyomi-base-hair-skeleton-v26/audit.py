from preview import *
import ctypes as ct,subprocess,csv
D=Path('scratch')
subprocess.run(['c++','-std=c++17','-O3','-shared','paint.cpp','-o',str(D/('paint'+str(__import__('os').getpid())+'.so'))],check=True)
paint=ct.CDLL(str(D/('paint'+str(__import__('os').getpid())+'.so'))).paint
paint.restype=None
def raster(start,points,colors,order,w=256):
    im=np.full((w,w,3),[245,246,252],np.uint8)
    args=[start,points,colors,order,im]
    assert all(a.flags.c_contiguous for a in args)
    paint(w,len(order),*[ct.c_void_p(a.ctypes.data) for a in args])
    return im
def fade(n,a):
    if not n.startswith('F'):return np.ones_like(a)
    t=np.clip(np.minimum(a-(135 if n.startswith('F5') else 104),(225 if n.startswith('F1') else 256)-a)/24,0,1)
    return 1-t*t*(3-2*t)
