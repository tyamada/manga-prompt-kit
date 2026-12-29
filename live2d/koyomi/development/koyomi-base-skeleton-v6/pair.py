from base6 import *
q=np.load('single.npy')
w=fk(unpack(q))[0]['Wrist.R']
rng=np.random.default_rng(781)
opts=[]
for trial in range(45):
 n=512
 x=q[rng.integers(0,len(q),n)].copy()
 x[:,65:74]=q[rng.integers(0,len(q),n),24:33]
 p,r=fk(unpack(x))
 R=p['Wrist.R'];L=p['Wrist.L']
 score=norm(R-[74,1090,255])+norm(L-[-65,1100,138])
 def orient(a,b,c):
    d=b-a; e=c-a
    return d[:,0]*e[:,1]-d[:,1]*e[:,0]
 A=p['Elbow.R'];B=p['Elbow.L']
 intersect=(orient(A,R,B)*orient(A,R,L)<0)&(orient(B,L,A)*orient(B,L,R)<0)
 ok=intersect&(R[:,0]>30)&(L[:,0]<-30)
 for t in [1,.85,.67,.5,.36,.23]:
    if not ok.any():break
    y=x[ok]*t
    y[:,[26,67]]*=t**2
    y[:,[27,68]]*=1+.6*(1-t)
    p,r=fk(unpack(y))
    keep=np.min(list(body(p,r)[1].values()),0)>2
    if t==.85:
        a,b,c,d=[p[k] for k in ('Elbow.R','Wrist.R','Elbow.L','Wrist.L')]
        keep&=(orient(a,b,c)*orient(a,b,d)<0)&(orient(c,d,a)*orient(c,d,b)<0)
    ok[ok]=keep
 for j in np.flatnonzero(ok):opts.append((score[j],x[j]))
print('pairs',len(opts))
for score,q in sorted(opts,key=lambda z:z[0])[:60]:
 t=np.linspace(0,1,41)[:,None]
 y=q*t
 y[:,[26,67]]*=t**2
 y[:,[27,68]]*=1+.6*(1-t)
 stats,bad=scan(y,True)
 if not bad:print(round(score),q[24:33].round(2),q[65:74].round(2),round(stats['body'].min(),2))
