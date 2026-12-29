from panels import *
def initial():
    q,l,h=scene();d=np.load('response.npz')
    h[:,18]+=d['back'][:,:,None]
    apply(h,d['offsets'],d['local'])
    return q,l,h,d['patches'],d['lift']
if __name__=='__main__':
    q,l,h,extra,t=initial()
    for a,n in [(1,0),(7,19)]:
        print(names[a],names[n])
        z=np.array([span(sheet(u[a]@m.T),sheet(u[n]@m.T)) for u,m in zip(h,view)])
        print(np.round(z[::60]).astype(int).T)
    for a in (16,9):
        s=transform(view,h[:,a])
        print(names[a],np.round(s[::180,::8,1,2]).astype(int))
        for sign in (1,-1):
            need=clearance(h[:,a],view[:,2]*sign)
            print(sign,np.round(need.max(1)[::180]).astype(int))
    print([(k,n) for k,n,e in extras])
