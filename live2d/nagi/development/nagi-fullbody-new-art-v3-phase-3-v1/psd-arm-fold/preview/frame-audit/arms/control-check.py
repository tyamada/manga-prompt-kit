from pathlib import Path
import sys,cv2 as cv,numpy as np,json,csv,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
work,cub=map(Path,sys.argv[1:3])
root=d.parents[2]/'runtime'
cs=json.loads((root/'motions/Sequence.motion3.json').read_text())['Curves']
names=[c['Id']for c in cs]
base=np.array([c['Segments'][1::3]for c in cs]).T
keys=['Upper','Depth','ArmTwist','ForeTwist','CuffOpen','HandPitch','HandRoll','HandDepth','ThumbCurl','IndexCurl','MiddleCurl','RingCurl','LittleCurl']
report=[]
tiles=[]
for s,i in [('R',130),('L',225)]:
 tests=[]
 for k in keys:
    z=names.index('Param'+k+s)
    for val in ([0,1] if k.endswith('Curl') or k=='CuffOpen' else [-.60,.60]):
        row=base[i].copy()
        row[z]=val
        tests.append(row)
 np.savetxt(work/'space-test.csv',tests,delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(work)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(root.glob('*.moc3')),','.join(str(p) for p in sorted(root.glob('texture_*.png'))),work/'space-test.csv',','.join(names)]
 frames=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,1024,640,3)
 for j,k in enumerate(keys):
    a,b=frames[2*j:2*j+2]
    pix=int((a!=b).any(axis=2).sum())
    report.append([i,k+s,pix])
    if s=='R' and k in ('HandPitch','HandRoll','ForeTwist','CuffOpen','LittleCurl','ThumbCurl'):
        im=Image.new('RGB',(480,220),'#182639')
        for col,pic in enumerate([a,b]):
            im.paste(Image.fromarray(pic[310:406,132:252]).resize((240,192)),(240*col,28))
        ImageDraw.Draw(im).text((8,2),k+('    0 / 1' if k.endswith('Curl') or k=='CuffOpen' else '    -0.6 / +0.6'),font=ImageFont.truetype('meiryo.ttc',16))
        tiles.append(np.array(im))
with (d/'control-check.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow(['F','制御','変更画素'])
 wr.writerows(report)
Image.fromarray(np.vstack([np.hstack(tiles[i:i+2]) for i in range(0,6,2)])).save(d/'controls.png')
print(report)
