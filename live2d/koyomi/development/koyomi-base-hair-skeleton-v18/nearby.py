"""Subframe inspection around past contacts and both B1/B7 transitions."""
from render import *
def main():
    q,l,h,p,t=load_scene()
    skin=V[F]
    log=[['first','second','frame240','lift_percent','samples','intersections']]
    for (a,b),f in zip(tests[-11:]+[(13,19),(13,19)],[408,1001,756,1020,1252,423,1049,956,1154,298,1132,329,415]):
        for pct in (0,25,50,75,100):
            g=pct/100
            rows=np.array([bend(h[i],g,rot(yaw[i],g*pitch[i])) for i in range(f-6,f+7)])
            count=0
            for j in range(193):
                i=min(j//16,11)
                r=rows[i]+(rows[i+1]-rows[i])*(j/16-i)
                count+=int(contact(sheet(r[a]),skin if b==21 else sheet(r[b])))
            log.append([names[a],names[b] if b<21 else 'scalp',f,pct,193,count])
    write('nearby.csv',log)
    print([r for r in log[1:] if r[-1]])
    assert not any(row[-1] for row in log[1:])
if __name__=='__main__':main()
