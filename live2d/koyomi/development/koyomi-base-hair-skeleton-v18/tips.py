"""Dense check of the B7/B8 tip transition around the half-turn."""
from render import *
def main():
    _,_,h,_,_=load_scene()
    rows=[['lift_percent','samples','B7_B8','B6_B7','B6_B8']]
    for percent in range(101):
        g=percent/100
        path=np.array([bend(h[i],g,rot(yaw[i],pitch[i]*g))[18:21] for i in range(706,725)])
        count=np.zeros(3,int)
        for t in np.arange(145)/8:
            i=min(int(t),17)
            a,b,c=map(sheet,path[i]+(path[i+1]-path[i])*(t-i))
            count+=[contact(b,c),contact(a,b),contact(a,c)]
        rows.append([percent,145,*count])
    write('tips.csv',rows)
    print('samples',sum(r[1] for r in rows[1:]),'crossings',np.sum(np.array(rows[1:])[:,2:],0))
    assert all(not sum(r[2:]) for r in rows[1:])
if __name__=='__main__':main()
