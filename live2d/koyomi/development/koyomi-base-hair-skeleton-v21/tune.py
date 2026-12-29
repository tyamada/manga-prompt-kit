from fit20 import *
def tune(j,q,h,s):
    f=np.arange(N)
    keys=np.where(visible[:,j])[0]*180
    for it in range(160):
        x=np.concatenate([q,h.reshape(N,-1,3)],1)+s[:,None]
        d=np.roll(x,-2,0)-x
        a=np.roll(d,-2,0)-d
        # v19 limits use even samples
        sd=norm(d)/np.where(np.arange(x.shape[1])<9,2.62494,2.73296)
        sa=norm(a[:,:9])/.08192
        accel=sa[::2].max()>sd[::2].max()
        loss=sa if accel else sd
        i,k=np.unravel_index(loss[::2].argmax(),loss[::2].shape);i*=2
        if loss[i,k]<=1:break
        target=(a if accel else d)[i,k]
        for width in ([20,10,6] if accel else [48,28,12]):
            u=((f-i-(2 if accel else 1)+720)%N-720)/width
            w=np.exp(-.5*u*u)*(1 if accel else -u)
            b=w[:,None]*target
            b-=periodic(keys,transform(view[keys].transpose(0,2,1),transform(view[keys],b[keys])*[1,1,0]),N)
            amount=(1-1/loss[i,k]+.005)*width**2/4 if accel else (1-1/loss[i,k]+.001)*width/2
            new=s+b*amount
            if frames_contact(h+new[:,None,None]).max()<0:
                s=new;break
        else:break
    print(names[j],it,sd[::2].max(),sa[::2].max(),flush=True)
    return s
if __name__=='__main__':
    q,L,h,p,t=load_scene()
    s=np.load('shift.npy')
    for j in range(21):s[:,j]=tune(j,q[:,j],h[:,j],s[:,j])
    np.save('tuned.npy',s)
