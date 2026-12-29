from fix import *
from cloth import *
for name in cases:
    print(name,end=' ')
    for correct,case in [(False,cases[name]),(True,fixed[name])]:
        _,p,r,_=evaluate(case,np.linspace(0,1,11),correct)
        cloth=garment(p,r,correct)
        print(' / '.join('%s %.2f-%.2f %d'%(k,z[:,0].min(),z[:,1].max(),z[:,2].max()) for k,m in cloth.items() if (z:=audit(m,m[:1]))[:,0].min()<.65 or z[:,1].max()>1.45 or z[:,2].max()),end=' | ')
    print()
