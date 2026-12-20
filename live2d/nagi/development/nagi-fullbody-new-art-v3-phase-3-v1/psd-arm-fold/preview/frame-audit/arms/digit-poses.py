from pathlib import Path
import sys,cv2 as cv,numpy as np,json,csv,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
work,cub=map(Path,sys.argv[1:3])
root=d.parents[2]/'runtime'
cs=json.loads((root/'motions/Sequence.motion3.json').read_text())['Curves']
names=[c['Id']for c in cs]
base=np.array([c['Segments'][1::3]for c in cs]).T
labels=['Thumb','Index','Middle','Ring','Little']
keys=[names.index('Param'+n+'CurlR') for n in labels]
out=Image.new('RGB',(1412,2396),'#142237')
font=ImageFont.truetype('meiryo.ttc',19)
draw=ImageDraw.Draw(out)
draw.text((16,10),'両手の指先　／　各指を単独で曲げたときの変化量（下段の数値は画素数）',font=font)
for j,title in enumerate(['基準','親指','人差し指','中指','薬指','小指']):
 draw.text((120+j*216,52),title,font=font,fill='#bed5ed')
rows=[]
for j,i in enumerate([57,130,132,135,137,141,0,0,225,225,50,120]):
 side='L' if j in (7,9) else 'R'
 keys=[names.index('Param'+n+'Curl'+side) for n in labels]
 tests=np.tile(base[i],(6,1));tests[:,keys]=0
 if i==0:tests[:,names.index('ParamSeparateFingers'+side)]=1
 for k,key in enumerate(keys):tests[k+1,key]=1
 np.savetxt(work/'digit-poses.csv',tests,delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(work)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(root.glob('*.moc3')),','.join(str(p)for p in sorted(root.glob('texture_*.png'))),work/'digit-poses.csv',','.join(names)]
 pics=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,1024,640,3)
 delta=np.any(pics[1:]!=pics[:1],axis=3)
 y,x=np.where(delta.any(axis=0))
 assert len(x)>0
 x0,y0=int((x.max()+x.min())/2)-52,int((y.max()+y.min())/2)-40
 sy=82+j*192
 draw.text((20,sy+63),f'F{i} {side}',font=font)
 for k,im in enumerate(pics):
    view=im[y0:y0+80,x0:x0+104].copy()
    if k:
        mark=delta[k-1,y0:y0+80,x0:x0+104]
        view[mark]=.55*view[mark]+.45*np.array([25,176,156])
        rows.append([i,side,labels[k-1],int(delta[k-1].sum())])
        draw.text((120+k*216,sy+160),str(rows[-1][-1]),font=font)
    out.paste(Image.fromarray(view).resize((208,160)),(120+k*216,sy))
out.save(d/'digit-poses.png')
with (d/'digit-poses.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows([['F','model_side','digit','changed_pixels'],*rows])
print(rows)
assert min(q[-1] for q in rows)>0
