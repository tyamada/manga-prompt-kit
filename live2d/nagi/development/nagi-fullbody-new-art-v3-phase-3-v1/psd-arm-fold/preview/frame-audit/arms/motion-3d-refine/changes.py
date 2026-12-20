from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,numpy as np
p=Path(__file__).resolve().parent
def read(n):return list(csv.reader((p/n).read_text(encoding='utf-8-sig').splitlines()))[1:]
rows=read('before-after.csv')
assert len(rows)==1134
for n,c in [('motion.csv',5670),('twist.csv',1134),('art.csv',2290),('cuts.csv',12)]:
 assert len(read(n))==c
for n,cols in [('motion.csv',slice(6,9)),('twist.csv',slice(7,11))]:
 a,b=read(n),read('../motion-3d/'+n)
 assert all([float(v) if v else None for v in x[cols]]==[float(v) if v else None for v in y[cols]] for x,y in zip(a,b) if x[1]=='待機' or int(x[0])>=279 or int(x[0])==130)
assert all(float(x[i])==0 for x in read('cuts.csv') for i in (3,5,6,7))
M=np.array([[float(v) if v else np.nan for v in row[5:]] for row in rows]).reshape(567,2,-1)
w=read('windows.csv')
assert all(float(b[i])<float(a[i]) for a,b in zip(w[:5],w[5:]) for i in [5,6,7,8,9,10,11,12])
canvas=Image.new('RGB',(1500,1030),'#eef3f7')
d=ImageDraw.Draw(canvas)
def text(x,y,s,n=19,c='#15324b'):
 d.text((x,y),s,font=ImageFont.truetype('meiryo.ttc',n),fill=c,anchor='lm')
d.rectangle((0,0,1500,90),fill='#14273d')
text(28,44,'瀬尾 凪     /     3Dボーンの調整前後     •     30 fps',29,'white')
colors=['#ba672c','#007a77']
for k,l in enumerate(['修正前','修正後']):
 x=1130+k*170
 d.line((x,44,x+39,44),colors[k],6);text(x+53,44,l,20,'white')
for j,t in enumerate(['3D移動量   px/コマ','傾斜変化   °/コマ','前腕のひねり変化   °/コマ','指先と原画の差   px']):
 text(238+j*316,123,t,18)
for i,title in enumerate(['手振り・掌を返す','手振り・下ろす','説明・差し出す','お礼・寄せる','お礼・戻す']):
 a,b=map(int,w[i][:2]); y=157+i*159
 text(24,y+38,title,21)
 text(24,y+76,'F%d〜%d   %s'%(a,b,'右腕' if i<3 else '両腕'),17)
 text(24,y+107,'%.3f〜%.3f 秒'%(float(rows[2*a][2]),float(rows[2*b][2])),16)
 for j,h in enumerate([14,18,22,4]):
  x=222+316*j
  data=M[a:b+1,:1 if i<3 else 2,h:h+2]
  vals=(np.mean if j==3 else np.max)(data,axis=1)
  lim=np.nanmax(vals)*1.1
  d.rounded_rectangle((x,y,x+301,y+144),10,'white')
  for k in range(2):
   text(x+15+k*142,y+23,('平均 ' if j==3 else '最大 ')+f'{(np.nanmean if j==3 else np.max)(vals[:,k]):.2f}',16,colors[k])
   pts=[(x+16+u*268/(b-a),y+130-v*90/lim) for u,v in enumerate(vals[:,k]) if np.isfinite(v)]
   if j!=3:d.line(pts,colors[k],3)
   for xx,yy in pts:
    r=5 if k==0 else 3
    d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=colors[k])
text(25,982,'横軸は時刻、縦軸は区画ごとにゼロ基準。左3列は各コマの最大値。右端は同時刻の原画がある位置だけに点を表示。',19)
canvas.save(p/'changes.png')
