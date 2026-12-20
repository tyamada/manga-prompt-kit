import csv,statistics as st
from pathlib import Path
d=Path(__file__).resolve().parent
with (d/'waist.csv').open(encoding='utf-8-sig')as f:rows=list(csv.reader(f))[1:]
frames={}
for row in rows:
 if row[2]:frames.setdefault(int(row[0]),[]).append(row)
assert len(frames)==34
for col in [11,15]:
 diffs=[st.mean(abs(float(r[col])-float(r[7])) for r in data) for data in frames.values()]
 points={int(r[0]):float(r[col])for r in rows}
 print(col,len(diffs),round(st.mean(diffs),3),max((abs(points[i]-points[i-1]),i)for i in range(199,279)))
print([(i,float(rr[0][-1])) for i,rr in frames.items()])

from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1160,490),'#fafafa')
g=ImageDraw.Draw(im)
def label(x,y,text,size=18,color='#243349'):
 g.text((x,y),text,font=ImageFont.truetype('meiryo.ttc',size),fill=color)
label(36,16,'お礼　ウエスト上端の中央が左右より下がる量（px）',25)
def xy(i,height):return (78+12.9*(i-198),390-37*float(height))
for value in range(0,9,2):
 x,y=xy(198,value)
 g.line((x,y,1110,y),fill='#d3dbe2',width=1)
 label(42,y-13,str(value))
for i in range(198,279,10):
 x,y=xy(i,0)
 label(x-23,y+9,f'{(i-198)/30:.2f}',16)
for col,color,name,xx in [(11,'#9b8397','前版',615),(15,'#007669','今回',801)]:
 pts={int(r[0]):float(r[col])for r in rows}
 g.line([xy(i,h)for i,h in pts.items()],fill=color,width=4)
 g.line((xx,67,xx+44,67),fill=color,width=4)
 label(xx+54,53,name)
for i,data in frames.items():
 for r in data:
    x,y=xy(i,r[7])
    g.ellipse((x-5,y-5,x+5,y+5),fill='#d46017',outline='white')
label(982,53,'● 原画',19,'#c45410')
label(74,446,'動作開始からの秒数　　原画は同じ時刻の別案も表示。線は動画を30 fpsで測った値。',16)
im.save(d/'waist-curve.png')
