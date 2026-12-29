from geometry import *
N=1440
yaw=np.arange(N)/4
pitch=32*np.sin(np.deg2rad(2*yaw))
view=rot(yaw)
raised=rot(yaw,pitch)
def scene():
    model=np.load('clear.npz')
    q,L=model['q'],model['L']
    offsets=ribbon_data()
    frames=np.empty((N,21,9,3));frames[::2]=q
    frames[1::2]=enforce((q+np.roll(q,-1,0))/2,L)
    cloth=[]
    for f,x in enumerate(frames):
        i=f//2
        cloth.append(bands(x,yaw[f],offsets[i] if f%2==0 else (offsets[i]+offsets[(i+1)%720])*.5))
    return frames,L,np.array(cloth)
def extra_mesh(row,angle,outline):
    M=rot(angle)
    ab=outline@M[:2];z=row[:,1]@M[2]
    axis=normalized(ab[0]-ab[1]);axis[0]=axis[1];axis[-1]=axis[-2]
    return z[:,None,None]*M[2]+np.stack([ab[0]+.625*axis,ab.mean(0),ab[1]-.625*axis],1)
def turn_out(x,theta):
    c=np.cos(theta);s=np.sin(theta)
    a,b,z=np.moveaxis(x,-1,0)
    dx,dz=-.8,.6
    horiz=dx*a+dz*z
    shift=(c-1)*horiz-b*s
    return np.stack([a+dx*shift,b*c+horiz*s,z+dz*shift],-1)
