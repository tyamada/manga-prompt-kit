import sys,csv,json,subprocess as sp
from pathlib import Path
import numpy as np
d=Path(__file__).resolve().parent
w,cub,jdk=map(Path,sys.argv[1:4])
run=d.parents[2]/'runtime'
jar=cub/'lib/Live2DCubismCore.jar'
prior=d.parents[3]/'psd-arm-fold/preview/frame-audit/arms'
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(p,rows):
 with (d/p).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
art=read(prior/'ray-fit/fingers.csv')
names=['Thumb','Index','Middle','Ring','Little']
src=(prior/'CuffProbe.java').read_text().replace('CuffProbe','FingerProbe')
poses=['PalmR','FrontPalm','OfferPalm','SpreadHand','CurlHand','ReleaseHand','RelaxR','RelaxL','ThanksR','ThanksL','NarrowHand','OpeningOffer']
src=src[:src.index('int[] target')]+'int[] target={'+','.join('ids.indexOf("'+p+n+'")' for p in poses for n in names)+',ids.indexOf("Hand_L"),ids.indexOf("Hand_R")};\n'+src[src.index('var scale'):]
src=src.replace('for(String row:', 'int f=-1;for(String row:').replace('model.update();','model.update();f++;').replace('var out=new StringJoiner(",");','float op=draw.getOpacities()[index];if(op<.005)continue;var out=new StringJoiner(",");out.add(""+f);out.add(ids.get(index));out.add(""+op);')
(w/'FingerProbe.java').write_text(src)
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',jar,'-d',w,w/'FingerProbe.java'],check=True)
cs={c['Id']:c['Segments'][1::3] for c in json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']}
np.savetxt(w/'finger-test.csv',np.array(list(cs.values())).T,delimiter=',',fmt='%.7g')
cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(jar),'FingerProbe',next(run.glob('*.moc3')),w/'finger-test.csv',','.join(cs)]
# Local axes from extract.py. Sample the displayed form on its regular grid.
tips={
    'OfferPalm':[(37,49,37,72),(55,58,69,82),(61,53,71,77),(66,47,73,70),(69,40,73,56)],
    'SpreadHand':[(22,36,9,46),(38,46,51,67),(49,44,62,60),(57,41,70,55),(64,34,74,43)],
    'CurlHand':[(31,49,23,65),(47,55,58,72),(54,50,65,65),(62,45,70,57),(66,38,74,43)],
    'ReleaseHand':[(43,51,39,71),(59,64,73,89),(65,59,81,88),(72,53,84,78),(77,49,85,68)]
}
# Side views. Segment endpoints follow visible strokes, including the
# short exposed portions between overlapping fingers.
tips['ThanksR']=[(67,44,68,64),(61,57,65,84),(56,57,60,89),(51,55,55,82),(46,51,51,74)]
tips['ThanksL']=[(103-x,y,103-u,v) for x,y,u,v in tips['ThanksR']]
tips['NarrowHand']=[(65,42,68,60),(61,52,61,72),(56,52,57,78),(52,50,53,72),(48,46,49,65)]
tips['OpeningOffer']=tips['NarrowHand']
tips['RelaxR']=[(25,40,24,60),(9,54,16,77),(13,53,20,74),(16,55,21,70),(17,55,22,65)]
tips['RelaxL']=[(32-x,y,32-u,v) for x,y,u,v in tips['RelaxR']]
tips['PalmR']=[(30,46,16,61),(44,67,41,94),(55,68,59,97),(65,64,72,88),(74,58,84,72)]
tips['FrontPalm']=[(29,34,16,47),(43,41,53,51),(54,38,66,45),(61,32,72,36),(67,24,76,26)]
frames={}
for line in sp.check_output(cmd).decode().splitlines():
 f,key,op,vals=line.split(',',3)
 drawn=key.startswith('Hand_')
 for n in names if drawn else [next(n for n in names if key.endswith(n))]:
  pose=('RelaxR' if key=='Hand_L' else 'RelaxL') if drawn else key[:-len(n)]
  side=int(pose in ('RelaxL','ThanksL'))
  col=names.index(n)
  W,H=(33,80) if pose.startswith('Relax') else (104,108)
  c,r=W//7,H//7
  grid=np.fromstring(vals,sep=',').reshape(r+1,c+1,2)
  def sample(p):
     x,y=p/[W,H]*[c,r]
     a,b=int(x),int(y)
     return np.einsum('i,j,ijk->k',[1-y+b,y-b],[1-x+a,x-a],grid[b:b+2,a:a+2])
  a,b=np.asarray(tips[pose][col]).reshape(2,2)
  u,v=sample(a),sample(b)
  mid=sample((a+b)/2)
  frames.setdefault((int(f),side,col),[]).append((float(op),key if drawn else pose,u,v,mid))
rows=[['F','動作','秒','本人側','指','絵','不透明度','根X','根Y','先X','先Y','投影長','角度','中点の曲がり','前移動','次移動','二階差','角度変化','原画','絵X','絵Y','絵先との差','骨先との差','絵変更']]
def get(i,s,n):
 g=frames.get((i,s,n))
 return max(g,key=lambda t:t[0]) if g else None
norm=np.linalg.norm
for idx,row in enumerate(art):
 i,s,n=idx//10,idx//5%2,idx%5
 cur=get(i,s,n)
 if cur is None:
    rows.append(row[:5]+['一枚手']+['']*12+row[15:18]+['']*3);continue
 op,pose,u,v,m=cur
 prev,nxt=get(i-1,s,n),get(i+1,s,n)
 def angle(u,v):return np.degrees(np.arctan2(*(v-u)[::-1]))
 vals=[op,*u,*v,norm(v-u),angle(u,v),norm(m-(u+v)/2),norm(v-prev[3]) if prev else '',norm(v-nxt[3]) if nxt else '',norm(prev[3]+nxt[3]-2*v) if prev and nxt else '',abs((angle(u,v)-angle(*prev[2:4])+180)%360-180) if prev else '']
 err=norm(v-np.array(row[16:18],float)) if row[16] else ''
 vals+=row[15:18]+[err,norm(v-np.array(row[8:10],float)),int(prev[1]!=pose) if prev else '']
 rows.append(row[:5]+[pose]+[round(x,2) if isinstance(x,float) else x for x in vals])
write('digits.csv',rows)
print(len(frames),len(rows)-1)
