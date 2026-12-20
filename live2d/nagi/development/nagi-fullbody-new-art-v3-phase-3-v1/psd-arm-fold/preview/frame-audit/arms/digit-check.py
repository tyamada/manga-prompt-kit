import sys,csv,json,subprocess as sp
from pathlib import Path
import numpy as np
d=Path(__file__).resolve().parent
w,cub,jdk=map(Path,sys.argv[1:4])
run=d.parents[2]/'runtime'
jar=cub/'lib/Live2DCubismCore.jar'
names=['Thumb','Index','Middle','Ring','Little']
src=(d/'CuffProbe.java').read_text().replace('CuffProbe','FingerProbe')
src=src[:src.index('int[] target')]+'int[] target={'+','.join('ids.indexOf("'+p+n+'")' for p in ('PalmR','FrontPalm','OfferPalm','SpreadHand','CurlHand','ReleaseHand','RelaxR','RelaxL','ThanksR','ThanksL','NarrowHand','OpeningOffer') for n in ['']+names)+'};\n'+src[src.index('var scale'):]
(w/'FingerProbe.java').write_text(src)
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',jar,'-d',w,w/'FingerProbe.java'],check=True)
def curves(root):
 return {c['Id']:c['Segments'][1::3] for c in json.loads((root/'motions/Sequence.motion3.json').read_text())['Curves']}
cs=curves(run)
assert cs['ParamWaistBend']==curves(d.parents[3]/'psd-arm-curve/runtime')['ParamWaistBend']
out=[]
for group,frame in enumerate([57,130,141,132,135,137,0,0,225,225,50,120]):
 rows=np.tile([v[frame] for v in cs.values()],(6,1))
 side='L' if group in (7,9) else 'R'
 if frame==0:rows[:,list(cs).index('ParamSeparateFingers'+side)]=1
 for j,n in enumerate(names):
    k=list(cs).index('Param'+n+'Curl'+side)
    rows[:,k]=0
    rows[j+1,k]=1
 np.savetxt(w/'finger-test.csv',rows,delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(jar),'FingerProbe',next(run.glob('*.moc3')),w/'finger-test.csv',','.join(cs)]
 data=np.array([np.fromstring(line,sep=',') for k,line in enumerate(sp.check_output(cmd).decode().splitlines()) if k//6%12==group]).reshape(6,6,-1,2)
 for i,delta in enumerate(np.linalg.norm(data[1:]-data[0],axis=-1).max(axis=-1)):
    assert delta[i+1]>1 and np.delete(delta,i+1).max()<.001
    out.append([frame,side,names[i],*delta.round(3)])
with (d/'digit-check.csv').open('w',newline='',encoding='utf-8-sig') as f:
 csv.writer(f,lineterminator='\n').writerows([['F','model_side','control','Palm',*names],*out])
print('60 finger checks and WaistBend passed')
