from optimize import *
for s in range(3):
    best=np.loadtxt(f'choice{s}.txt',dtype=int)
    build(s,np.r_[best,best[0]][np.arange(721)//30])
