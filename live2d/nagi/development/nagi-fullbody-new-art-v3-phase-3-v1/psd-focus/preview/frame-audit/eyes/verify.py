import sys,subprocess as sp,json,numpy as np,hashlib
from pathlib import Path
w,cub,r,base=map(Path,sys.argv[1:])
def get(root):
 run=root/'runtime'
 cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
 np.savetxt(w/'turn-test.csv',np.array([c['Segments'][1::3]for c in cs]).T[398:495],delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p)for p in sorted(run.glob('texture_*.png'))),w/'turn-test.csv',','.join(c['Id'] for c in cs)]
 with sp.Popen(cmd,stdout=sp.PIPE)as p:
    hashes=[]
    for i in range(97):
        b=p.stdout.read(640*1024*3)
        assert len(b)==640*1024*3
        hashes.append(hashlib.sha256(b).hexdigest())
    assert p.wait()==0
    return hashes
a,b=get(base),get(r)
print(sum(x==y for x,y in zip(a,b)))
(Path(__file__).parent/'verification.csv').write_text('F,before_sha256,after_sha256\n'+''.join(f'{398+i},{x},{y}\n' for i,(x,y) in enumerate(zip(a,b))))
