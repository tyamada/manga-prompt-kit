from base6 import *
def stabilize(mesh,p,r,width,rate):
    # Filter in pelvis space and share a single vertex row at the waist.
    sh=mesh['shirt']
    belt=mesh['belt']
    a=np.concatenate([sh[:,7:],belt[:,1:]],1)
    origin=p['Pelvis'][:,None,None]
    rotation=r['Pelvis'][:,None]
    local=(a-origin)@rotation
    filtered=smooth(local.reshape(len(a),-1),width*rate).reshape(local.shape)
    strength=np.r_[np.linspace(0,1,13),np.ones(5)]
    fade=np.sin(np.pi/2*np.minimum(1,np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])/(12*rate)))**2
    strength=fade[:,None]*strength
    a=origin+(local+(filtered-local)*strength[:,:,None,None])@rotation.transpose(0,1,3,2)
    sh[:,7:]=a[:,:13]
    belt[:]=a[:,12:]
    return mesh
