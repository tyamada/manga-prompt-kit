"""Inspect the three closest transitions at 1/16 of the stored sampling interval."""
from finish import *
def main():
    q,l,h,p,t=load_scene()
    log=[['pair','lift_percent','samples','contacts']]
    for a,f in [(11,744),(8,869),(7,779)]:
        for pct in range(0,101,5):
            g=pct/100
            rows=np.array([bend(h[i],g,rot(yaw[i],g*pitch[i]))[[3,a]] for i in range(f-6,f+7)])
            samples=0
            count=0
            for j in range(12*16+1):
                i=min(j//16,11)
                first,second=rows[i]+(rows[i+1]-rows[i])*(j/16-i)
                count+=int(contact(sheet(first),sheet(second)))
                samples+=1
            log.append(['F4_'+names[a],pct,samples,count])
    write('detail.csv',log)
    assert sum(r[-1] for r in log[1:])==0
if __name__=='__main__':main()
