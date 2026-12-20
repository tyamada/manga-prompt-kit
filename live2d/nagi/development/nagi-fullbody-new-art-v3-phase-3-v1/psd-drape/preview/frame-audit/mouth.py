import sys,subprocess as sp,json,numpy as np,hashlib
from pathlib import Path
w,cub,r,base=map(Path,sys.argv[1:])
def get(root):
 run=root/'runtime'
 cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
 np.savetxt(w/'mouth-test.csv',np.array([c['Segments'][1::3]for c in cs]).T[504:567],delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p)for p in sorted(run.glob('texture_*.png'))),w/'mouth-test.csv',','.join(c['Id'] for c in cs)]
 with sp.Popen(cmd,stdout=sp.PIPE)as p:
    hashes=[]
    for i in range(63):
        b=p.stdout.read(640*1024*3)
        assert len(b)==640*1024*3
        hashes.append(np.frombuffer(b,np.uint8).reshape(1024,640,3))
    assert p.wait()==0
    return hashes
a,b=get(base),get(r)
import csv
with (Path(__file__).parent/'mouth-check.csv').open('w',newline='') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['F','different_pixels','max_rgb','mean_rgb','xmin','ymin','xmax','ymax'])
 for i,(x,y) in enumerate(zip(a,b)):
    diff=np.abs(x.astype(np.int16)-y)
    yy,xx=np.where(diff.max(2)>0)
    writer.writerow([504+i,len(xx),diff.max(),diff.mean(),*([xx.min(),yy.min(),xx.max(),yy.max()] if len(xx) else ['']*4)])
