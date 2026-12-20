import sys,subprocess as sp,json,numpy as np,hashlib
from pathlib import Path
w,cub,r,base=map(Path,sys.argv[1:])
def get(root):
 run=root/'runtime'
 cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
 np.savetxt(w/'waist-test.csv',np.array([c['Segments'][1::3]for c in cs]).T[198:279],delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p)for p in sorted(run.glob('texture_*.png'))),w/'waist-test.csv',','.join(c['Id'] for c in cs)]
 with sp.Popen(cmd,stdout=sp.PIPE)as p:
    hashes=[]
    for i in range(81):
        b=p.stdout.read(640*1024*3)
        assert len(b)==640*1024*3
        hashes.append(np.frombuffer(b,np.uint8).reshape(1024,640,3)[375:414,290:351].copy())
    assert p.wait()==0
    return hashes
import csv
def curve(root):
 data=json.loads((root/'runtime/motions/Sequence.motion3.json').read_text())
 return next(k['Segments'] for k in data['Curves'] if k['Id']=='ParamWaistBend')
assert curve(base)==curve(r)
a,b=get(base),get(r)
with (Path(__file__).parent/'waist-check.csv').open('w',newline='')as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['F','different_pixels','original_sha256','current_sha256'])
 for i,(x,y)in enumerate(zip(a,b)):
    writer.writerow([i+198,int(np.any(x!=y,axis=2).sum()),hashlib.sha256(x).hexdigest(),hashlib.sha256(y).hexdigest()])
print('waist matches',sum(np.array_equal(x,y)for x,y in zip(a,b)))
assert np.array_equal(a,b)
