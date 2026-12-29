from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,numpy as np
D=Path('scratch')
colors=set(tuple(bytes.fromhex(line.split()[1][1:])) for line in (D/'spec.tsv').read_text().splitlines())
lut=np.full((256,256,256),2,'u1')
for j,t in enumerate([24,8]):
    for r,g,b in colors|{(245,245,252)}:
        lut[max(0,r-t):r+t+1,max(0,g-t):g+t+1,max(0,b-t):b+t+1]=1-j
def font(size,bold=False):
    return ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob('*角* W%d.ttc'%(6 if bold else 4)))),size)
pic=Image.new('RGB',(1440,1016),'#f5f6fc')
d=ImageDraw.Draw(pic)
d.rectangle([0,0,1440,85],fill='#26223d')
d.text((44,42),'小坂こよみ   /   回転途中の毛束の色',font=font(32,True),fill='white',anchor='lm')
d.text((1390,42),'通常回転    •    Apple M5   /   Metal',font=font(22),fill='#ebe6ff',anchor='rm')
stats=[]
for k,v in enumerate([25,26]):
    a=np.memmap(D/f'v{v}.rgb',mode='r',dtype='u1',shape=(4320,256,256,3))
    counts=[]
    for row in a:
        dist=lut[tuple(row.transpose(2,0,1))]
        counts.append([np.count_nonzero(dist),np.count_nonzero(dist==2)])
    stats.append(np.array(counts))
    for j,t in enumerate([397,447,975,1179]):
        x,y=360*j,158+420*k
        d.text((180+360*j,124),f'{t/4}°',font=font(25,True),fill='#322f55',anchor='mm')
        im=Image.frombytes("RGBA",(1024,1024),(D/f'gpu{v}_{t}.raw').read_bytes()).convert('RGB')
        pic.paste(im.crop((112,0,912,800)).resize((356,356),Image.Resampling.LANCZOS),(x+2,y))
        d.text((x+180,y+378),f'v{v}    混色  {counts[t][0]:,} 点',font=font(21,True),fill='#61418a' if k else '#5d637b',anchor='mm')
pic.save('metal.png')
with open('metal-color.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['mode','angle','mix25','strong25','mix26','strong26'])
    for i,(a,b) in enumerate(zip(*stats)):w.writerow([i//1440,(i%1440)/4,*a,*b])
for a in stats:print(a.mean(0),a.max(0),a.reshape(3,-1,2).mean(1),a.reshape(3,-1,2).max(1))
for d0 in (0,1):
    diff=(stats[1]-stats[0])[:,d0];i=diff.argmax()
    print('worse',sum(diff>0),'better',sum(diff<0),'worst',i//1440,(i%1440)/4,stats[0][i],stats[1][i])
