from pathlib import Path
import sys,json,csv,subprocess as sp
import numpy as np
from PIL import Image,ImageDraw,ImageFont
w,cub=map(Path,sys.argv[1:3])
d=Path(__file__).resolve().parent
run=d.parents[2]/'runtime'
cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
keys=[c['Id'] for c in cs]
track=np.array([c['Segments'][1::3] for c in cs]).T
def render(rows):
 np.savetxt(w/'hand-switch.csv',rows,delimiter=',',fmt='%.7g')
 cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p) for p in sorted(run.glob('texture_*.png'))),w/'hand-switch.csv',','.join(keys)]
 return np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,1024,640,3)
canvas=Image.new('RGB',(980,602),'#162237')
text=ImageDraw.Draw(canvas)
font=ImageFont.truetype('meiryo.ttc',18)
text.text((16,10),'待機の手　／　通常表示、分割表示、差の強調、指の曲げ（単独操作）',font=font)
result=[]
for side,label,x,j in [('R','画面左',155,0),('L','画面右',388,1)]:
 k=keys.index('ParamSeparateFingers'+side)
 tests=np.tile(track[0],(3,1))
 tests[1:,k]=1
 for digit,v in zip(['Thumb','Index','Middle','Ring','Little'],[.25,.2,.6,.75,1]):
    tests[2,keys.index('Param'+digit+'Curl'+side)]=v
 a,b,c=render(tests)
 diff=np.abs(a.astype(int)-b)
 area=diff.max(2)>0
 result.append([0,side,0,1,area.sum(),(diff.max(2)>10).sum(),diff.max()])
 for t,im in enumerate([a,b,np.uint8(np.minimum(diff*4,255)),c]):
    canvas.paste(Image.fromarray(im[500:608,x:x+96]).resize((216,243)),(65+t*226,56+267*j))
 text.text((4,63+j*267),label,font=font)
 changes=np.flatnonzero(np.diff(track[:,k]))+1
 for i in changes:
    x1,x2=track[i-1:i+1,k]
    trial=np.tile(track[i],(2,1));trial[0,k]=x1
    before,after=render(trial)
    delta=np.abs(before.astype(int)-after).max(2)
    result.append([i,side,x1,x2,(delta>0).sum(),(delta>10).sum(),delta.max()])
canvas.save(d/'hand-switch.png')
with (d/'hand-switch.csv').open('w',encoding='utf-8-sig',newline='') as f: csv.writer(f,lineterminator='\n').writerows([['F','model_side','from','to','pixels','over10','peak'],*result])
