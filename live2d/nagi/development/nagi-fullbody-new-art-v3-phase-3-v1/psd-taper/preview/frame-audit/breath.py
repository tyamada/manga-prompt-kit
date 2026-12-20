from pathlib import Path
import json, numpy as np, subprocess as sp,sys,csv
out=Path(__file__).resolve().parent
dev=out.parents[3]
w,cub=map(Path,sys.argv[1:3])
def take(root):
 run=root/'runtime'
 cs=json.loads((run/'motions/Breathing.motion3.json').read_text())['Curves']
 np.savetxt(w/'breath.csv',np.array([c['Segments'][1::3] for c in cs]).T,delimiter=',',fmt='%.7g')
 return np.frombuffer(sp.check_output([cub/'jre/bin/java.exe','-Xmx2g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p)for p in sorted(run.glob('texture_*.png'))),w/'breath.csv',','.join(c['Id']for c in cs)]),np.uint8).reshape(-1,1024,640,3)
a=take(out.parents[2]/'psd-sleeve-depth')
b=take(out.parents[1])
assert len(a)==len(b)==133 and np.array_equal(a[0],b[0])
with (out/'breath.csv').open('w',newline='')as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow(['F','different_pixels','max_rgb','mean_rgb'])
 for i,(p,q) in enumerate(zip(a,b)):
    d=abs(p.astype(int)-q)
    wr.writerow([i,int((d.max(2)>0).sum()),int(d.max()),d.mean()])
print('matched frames',sum(np.array_equal(p,q)for p,q in zip(a,b)))
