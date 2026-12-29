from render import *
def check():
    q,l,h,patch,t=load_scene()
    skin=V[F]
    log=[['case','samples','F2_SR2','SL1_SL2','LL1_head','LL2_head','SL2_head','SL1_LL2','LL1_B8','B6_B8','F1_SL1','B7_B8','F4_LL1','F4_SL2','LL1_LL2','SL2_LL1','SL2_LL2','SL1_LL1','SL2_B8','B4_B7','F1_B7','F2_B7','F3_B7','F2_F4','F5_B7','LL2_B7','LL1_B7','F4_B7','F4_B8','F1_B8','F1_F4','F1_LL1','F2_B8','F2_F3','F3_SL1','F4_LL2','F4_SL1','F5_LL2','F5_scalp','F1_scalp','B7_scalp','F4_scalp','B1_B7','F2_F5','F3_F4','F3_SL2','F5_B3','F5_B6','F5_LR2']]
    for case in ['rest','half','lift','twice']:
        g=np.full(N,{'rest':0.,'half':.5,'lift':1.,'twice':0.}[case])
        if case=='twice':g=((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4
        m=rot(yaw,g*pitch)
        rows=np.array([bend(h[i],g[i],m[i])[[1,6,7,8,11,12,20,0,18,19,3,16,2,4,13,15,10]] for i in range(N)])
        counts=np.zeros(47,int)
        for frame in (rows+np.roll(rows,-1,0))/2:
            a,b,c,d,e,f,z,x,y,u,v,b4,f3,f5,b1,b3,lr2=map(sheet,frame)
            counts+=[contact(a,b),contact(c,d),contact(e,skin),contact(f,skin),contact(d,skin),contact(c,f),contact(e,z),contact(y,z),contact(x,c),contact(u,z),contact(v,e),contact(v,d),contact(e,f),contact(d,e),contact(d,f),contact(c,e),contact(d,z),contact(b4,u),contact(x,u),contact(a,u),contact(f3,u),contact(a,v),contact(f5,u),contact(f,u),contact(e,u),contact(v,u),contact(v,z),contact(x,z),contact(x,v),contact(x,e),contact(a,z),contact(a,f3),contact(f3,c),contact(v,f),contact(v,c),contact(f5,f),contact(f5,skin),contact(x,skin),contact(u,skin),contact(v,skin),contact(b1,u),contact(a,f5),contact(f3,v),contact(f3,d),contact(f5,b3),contact(f5,y),contact(f5,lr2)]
        log.append([case,N,*counts])
        print(log[-1],flush=True)
    write('midpoints.csv',log)
    assert not any(sum(row[2:]) for row in log[1:])
if __name__=='__main__':check()
