from pathlib import Path
import csv,sys,json,subprocess as sp,numpy as np
d=Path(__file__).resolve().parent
w,cub,jdk=map(Path,sys.argv[1:4])
jar=cub/'lib/Live2DCubismCore.jar'
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',jar,'-d',w,d/'UpperProbe.java'],check=True)
run=d.parents[2]/'runtime'
cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
params=np.array([c['Segments'][1::3]for c in cs]).T
np.savetxt(w/'upper.csv',params,delimiter=',',fmt='%.7g')
cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(jar),'UpperProbe',next(run.glob('*.moc3')),w/'upper.csv',','.join(c['Id']for c in cs)]
data=sp.check_output(cmd).decode().splitlines()
assert len(data)==1134
def read(name):
 with (d/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def save(name,rows):
 with (d/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def measure(g):
 mid=g.shape[2]//2
 p=g[:,18,mid-3:mid+4]
 v=p[:,-1]-p[:,0]
 a=p[:,3]-p[:,0]
 return (v[:,0]*a[:,1]-v[:,1]*a[:,0])/np.linalg.norm(v,axis=1)
arcs={}
for k,side in enumerate('RL'):
 grid=np.array([np.fromstring(line,sep=',') for line in data[k::2]]).reshape(567,22,-1,2)
 print(grid.shape)
 ang=np.degrees(np.arccos(1-.4*np.abs(params[:,[c['Id'] for c in cs].index('ParamUpper'+side)])))
 for i,h in enumerate(measure(grid)):arcs[str(i),'左右'[k],'上腕']=[round(ang[i],2),round(h,3)]
for a in read('roundness.csv'):arcs[a[0],a[3],'前腕']=[float(a[5]),float(a[9])]
rows=[['F','動作','動作秒','種別','原画F','原画','画面側','部位','モデル面外角','袖の弧高']+[p+k for p in ('原画','動画') for k in ['投影長','奥行き絶対値','面外角','始側幅','中央幅','終側幅','片側膨らみ','終側幅−始側幅']]+['幅変化の差','膨らみの差']]
def num(a):return float(a) if a else np.nan
def metrics(p,ww,L):
 t=num(p)
 h=np.sqrt(L*L-t*t) if t<=L else np.nan
 return [t,h,np.degrees(np.arctan2(h,t)),*map(num,ww),num(ww[2])-num(ww[0])]
both=read('both.csv')
for r,q in zip([r for r in read('arms.csv') if r[7]!='手'],both,strict=True):
 assert r[:8]==q[:8]
 L=124.9 if r[7]=='上腕' else 138.2
 x=metrics(r[14],q[8:12],L)
 y=metrics(r[21],q[12:16],L)
 v=x+y+[abs(x[-1]-y[-1]),abs(x[-2]-y[-2])]
 rows.append(q[:8]+arcs[q[0],q[6],q[7]]+[round(z,2) if np.isfinite(z) else '' for z in v])
save('arm-depth.csv',rows)
for part in ['上腕','前腕']:
 a=np.array([v for k,v in arcs.items() if k[2]==part and v[0]>=20])
 print(part,len(a),sum(a[:,1]>0),np.percentile(a[:,1],[0,50,100]))
 pairs={}
 for r in rows[1:]:
    if r[7]==part and r[3]=='指定' and r[8]>=20 and r[-1]!='':
        pairs.setdefault((r[0],r[6]),[]).append(r[-2:])
 arr=np.array([np.mean(v,axis=0) for v in pairs.values()])
 if len(arr):print(len(arr),np.median(arr,axis=0),(arr>[5,3]).sum(0))
for r in rows[1:]:
 if r[0] in ['39','130'] and r[6]=='左' and r[3]=='指定':print(r)
