import sys,json,csv,subprocess as sp
from pathlib import Path
import numpy as np
d=Path(__file__).resolve().parent
w,cub,jdk=map(Path,sys.argv[1:4])
jar=cub/'lib/Live2DCubismCore.jar'
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',jar,'-d',w,d/'CuffProbe.java'],check=True)
def probe(root):
 run=root/'runtime'
 cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
 params=np.array([c['Segments'][1::3]for c in cs]).T
 assert len(params)==567
 np.savetxt(w/'probe-arms.csv',params,delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(jar),'CuffProbe',next(run.glob('*.moc3')),w/'probe-arms.csv',','.join(c['Id']for c in cs)]
 data=sp.check_output(cmd).decode().splitlines()
 assert len(data)==567*4
 return [np.array([np.fromstring(line,sep=',') for line in data[k::4]]).reshape(567,-1,2) for k in range(4)],{c['Id'][5:]:params[:,k] for k,c in enumerate(cs)}
new,params=probe(d.parents[2])
old,_=probe(d.parents[3]/'psd-arm-curve')
import math
def arc(grid):
    # Signed distance from the middle vertex to the chord, toward the hand.
    v=grid[:,-1]-grid[:,0]
    a=grid[:,len(grid[0])//2]-grid[:,0]
    return (v[:,0]*a[:,1]-v[:,1]*a[:,0])/np.linalg.norm(v,axis=1)
def metrics(series,k):
    cuffs=series[k].reshape(567,5,5,2)
    sleeve=series[k+2].reshape(567,18,9,2)
    # Fluency of the rolled fabric at the cuff and at the end of the loose sleeve.
    return np.stack([arc(cuffs[:,3]),arc(sleeve[:,15,1:8])],axis=1)
values=np.array([[metrics(data,k) for k in range(2)] for data in (old,new)])
labels=[('待機',0),('手を振る',15),('待機',97),('説明',105),('待機',190),('お礼',198),('待機',279),('左右の重心移動',287),('待機',390),('顔の左右往復',398),('待機',495),('口の開閉',504)]
rows=[['F','動作','動作秒','画面側','短縮率','推定面外角','前版袖口弧高','前版袖本体弧高','今回袖口弧高','今回袖本体弧高']]
for i in range(567):
    name,start=next((s,t)for s,t in reversed(labels)if t<=i)
    for k,side in enumerate('RL'):
        frac=.78*abs(params['Depth'+side][i])
        angle=math.degrees(math.acos(1-frac))
        v=values[:,k,i,:].flatten()
        rows.append([i,name,round((i-start)/30,3)if name!='待機'else '','左右'[k],round(frac,4),round(angle,2),*v.round(3)])
        if (i,k)in [(0,0),(39,0),(51,0),(130,0),(137,0),(225,1),(235,1),(315,1)]:print(rows[-1])
with (d/'roundness.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
for low,high in [(0,20),(20,40),(40,60),(60,91)]:
    vals=np.array([a[6:]for a in rows[1:]if low<=a[5]<high])
    print(low,len(vals),np.median(vals,axis=0).round(2),np.min(vals,axis=0).round(2), (vals[:,2:]>.5).sum(0))
