from pathlib import Path
import csv,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
def read(p):
 with p.open(encoding="utf-8-sig") as f:return list(csv.reader(f))[1:]
prior=d.parents[3]/'psd-sleeve-depth/preview/frame-audit/arms'
old=read(prior/'arm-depth.csv')
new=read(d/'arm-depth.csv')
out=[['F','動作','動作秒','種別','原画F','原画','画面側','部位','面外角','弧高']+[p+k for p in ('原画','前版','今回') for k in ('始','中','終','終−始','終−中')]+['幅変化の差前','幅変化の差後','片側膨らみ差前','片側膨らみ差後']]
def triple(row,k):
 v=row[k:k+3]
 return v+[float(v[2])-float(v[i]) if v[i] and v[2] else '' for i in (0,1)]
for a,b in zip(old,new,strict=True):
 assert a[:8]==b[:8]
 out.append(b[:10]+triple(b,13)+triple(a,21)+triple(b,21)+[a[-2],b[-2],a[-1],b[-1]])
with (d/'taper.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(out)
for part in ['上腕','前腕']:
 pairs={}
 for r in out[1:]:
    if r[7]==part and r[3]=='指定' and float(r[8])>=20 and '' not in r[-4:]:
        pairs.setdefault((r[0],r[6]),[]).append(list(map(float,r[-4:])))
 arr=np.array([np.mean(v,axis=0)for v in pairs.values()])
 print(part,len(arr),np.mean(arr,axis=0).round(2), np.median(arr,axis=0), (arr>[5,5,3,3]).sum(0))
canvas=Image.new('RGB',(1190,1510),'#162237')
draw=ImageDraw.Draw(canvas)
large,small=[ImageFont.truetype('meiryo.ttc',n) for n in [25,19]]
draw.text((23,15),'袖の太さ   ／   原画・前版・今回',font=large)
draw.text((23,60),'単位は px。上腕は肩から肘、前腕は肘から手首の順。袖のしわや重なりで外縁の推定に誤差を含む。',font=small,fill='#bed5ed')
edges=cv.imread(str(d/'edges.png'))
for j,(i,side,part,k) in enumerate([(46,'左','前腕',1),(47,'左','前腕',2),(130,'左','前腕',3),(225,'右','前腕',4),(324,'右','上腕',5)]):
 r=next(r for r in out[1:] if r[0]==str(i) and r[6:8]==[side,part])
 print(*r[:3],*r[10:])
 top=105+j*280
 assert edges.shape==(1956,1160,3)
 strip=edges[326*k+30:326*(k+1),:870]
 canvas.paste(Image.fromarray(strip[:,:,::-1]).resize((750,255),Image.Resampling.LANCZOS),(20,top))
 draw.text((790,top+8),f'{r[1]}   {float(r[2]):.3f} 秒',font=large)
 draw.text((790,top+52),f'画面{side}の{part}    始側 → 中央 → 終側',font=small,fill='#bcd0ed')
 for l,col in enumerate(['#ffcf90','#c0cee1','#6be6d2']):
    widths=r[10+5*l:13+5*l]
    draw.text((790,top+100+l*46),['原画','前版','今回'][l]+'    '+'  →  '.join(str(int(float(v))) for v in widths),font=large,fill=col)
canvas.save(d/'taper.png')
