from audit import *
from PIL import Image
import sys
def series(folder,s):
    src=read(D/'old',s)
    spec=[line.split() for line in (folder/'spec.tsv').read_text().splitlines()]
    with open(folder/f'mesh{s}.bin','rb') as f:
        buf=[]
        for n,col,r in spec:
            v=np.fromfile(f,'>f4',721*(2+6*int(r))).reshape(721,-1).astype('f')
            if 'Strip' not in n:
                at=np.arange(721)
                t=at%30
                k=at[np.isin(t,[0,2,4,8,12,15,18,22,26,28])|(('Fan' in n)&(at%2==0))]
                for row in v.T:row[:]=np.interp(at,k,row[k])
            buf.append(v)
    start=np.cumsum([0]+[(v.shape[1]-2)//2 for v in buf],dtype='i')
    points=np.hstack([v[:,2:] for v in buf])
    rgba=np.array([[*bytes.fromhex(c[1:]),1] for n,c,r in spec],'f')
    z=np.stack([v[:,0] for v in buf],1)
    alpha=np.stack([v[:,1] for v in buf],1)
    for i in range(1441):
        k=i//2;l=(i+1)//2
        rgba[:,3]=(alpha[k]+alpha[l])/2
        yield start,(points[k]+points[l])/2,rgba,np.argsort(z[k]+z[l],kind='stable').astype('i')
def test(seq,path):
    with open(path,'w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['deg','mix','strong','area','visible','delta','pop','rgb','peak'])
        for i,state in enumerate(seq):
            start,pts,col,order=state
            if not i:
                lut=np.ones((256,256,256),dtype='u1')*2
                for j,t in enumerate([24,8]):
                    for r,g,b in np.vstack([col[:,:3],[245,246,252]]).astype(int):
                        lut[max(0,r-t):r+t+1,max(0,g-t):g+t+1,max(0,b-t):b+t+1]=1-j
            im=raster(*state)
            if i:
                dist=lut[tuple(im.transpose(2,0,1))]
                delta=np.abs(im.astype('i2')-last)
                pop=np.abs(im.astype('i2')-raster(start,pts,col,prev))
                w.writerow([i/4,np.count_nonzero(dist),np.count_nonzero(dist==2),np.count_nonzero(im[:,:,0]!=245),np.count_nonzero(col[:,3]),np.count_nonzero(delta.max(2)>20),pop.sum(),delta.sum(),delta.max()])
            prev=order.copy();last=im
    a=np.loadtxt(path,delimiter=',',skiprows=1)
    print(path,a.mean(0).round(2),a.max(0),a[a[:,1].argmax(),0],flush=True)
