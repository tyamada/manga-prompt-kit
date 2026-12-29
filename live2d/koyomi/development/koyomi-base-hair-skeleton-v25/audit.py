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
def baseline(s):
    o=read(D/'old',s)
    start=np.cumsum([0]+[(v.shape[1]-1)//2 for c,v in o.values()],dtype='i')
    points=np.hstack([v[:,1:] for c,v in o.values()]).astype('f')
    rgba=np.array([[*bytes.fromhex(c[1:]),1] for c,v in o.values()],'f')
    z=np.stack([v[:,0] for c,v in o.values()],1)
    alpha=np.stack([fade(n,np.arange(721)/2) for n in o],1)
    for i in range(1441):
        k=i//2;l=(i+1)//2
        rgba[:,3]=(alpha[k]+alpha[l])/2
        yield start,(points[k]+points[l])/2,rgba,np.argsort(z[k]+z[l],kind='stable').astype('i')
def measure(seq,folder,s):
    rows=[]
    for i,(start,points,col,order) in enumerate(seq):
        now=raster(start,points,col,order)
        if i:
            old=raster(start,points,col,prev)
            def diff(a,b):
                d=np.abs(a.astype(np.int16)-b)
                return [int((d.max(2)>20).sum()),int(d.sum())]
            rows.append([s,i/4,*diff(now,old),*diff(now,last)])
        prev=order.copy();last=now
    with open(D/f'{folder}{s}.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(rows)
    print(folder,s,sorted(rows,key=lambda r:-r[3])[:3],sorted(rows,key=lambda r:-r[5])[:2],flush=True)
if __name__=='__main__':
    for s in range(3):measure(baseline(s),'before',s)
