import sys,csv,subprocess,io
import numpy as np
from pathlib import Path
base,work,app=map(Path,sys.argv[1:4])
out=Path(__file__).resolve().parents[1]
rows=[]
for kind in ['turn','continuity']:
 pairs=[];images=[]
 for v,root in [(193,base),(194,work)]:
  moc=out.parent/out.name.replace('194',str(v))/'runtime'
  cmd=[str(app/'jre/bin/java.exe'),'-Djava.library.path='+str(app/'dll64'),'-cp',str(work)+';'+str(app/'lib/Live2DCubismCore.jar'),'EyeGeometry',str(next(moc.glob('*.moc3'))),str(work/f'compare/{kind}{v}-samples.csv')]
  pairs.append(np.loadtxt(io.BytesIO(subprocess.check_output(cmd)),delimiter=','))
  m=np.memmap(root/f'compare/{kind}-v{v}.rgb','uint8','r',shape=(97 if kind=='turn' else 567,960,640,3))
  images.append(m if kind=='turn' else m[398:495])
 assert np.array_equal(*pairs)
 for i in range(97):
  d=np.max(abs(images[0][i].astype('int16')-images[1][i]),axis=2)
  assert not d[:58].any()
  rows.append([kind,i,round(i/30,3),np.max(abs(pairs[0][i]-pairs[1][i])),int(d[:58].max()),int((d[129:145,270:375]>3).sum()),int((d[174:194,300:340]>3).sum())])
 print(kind,pairs[0].shape,'max eye geometry delta',abs(pairs[0]-pairs[1]).max())
with (out/'preview/guard.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['映像','F','秒','目10パーツの頂点と不透明度最大差','頭頂画素最大差','前髪を含む目周囲差3超の画素数','顎周囲差3超の画素数']);w.writerows(rows)
