from pathlib import Path
import json,numpy as np
from PIL import Image,ImageFont,ImageDraw
D=Path('scratch')
data=np.loadtxt('metal.csv',delimiter=',',skiprows=1)
assert data.shape==(8640,10)
def summarize(v):
    m=data[data[:,1]==v]
    assert len(m)==4320
    x=np.array([np.loadtxt(f'mix{v}-{i}.csv',delimiter=',',skiprows=1) for i in range(3)])
    assert x.shape==(3,1440,9)
    stats={}
    for j,name in enumerate(['mixed','strong','area','visible','temporal','orderDelta','rgb','peak'],1):
        a=x[:,:,j]
        stats[name]=dict(mean=a.mean(),max=a.max(),perModeMean=a.mean(1).tolist(),perModeMax=a.max(1).tolist())
    for j,name in enumerate(['draws','triangles','core','encode','gpu','wall'],4):
        a=m[:,j]
        stats[name]=dict(mean=a.mean(),max=a.max(),median=np.median(a),p95=np.percentile(a,95),p99=np.percentile(a,99),runs=[np.median(a[:2160]),np.median(a[2160:])])
    return stats
r={v:summarize(v) for v in [25,26]}
Path('results.json').write_text(json.dumps(r,indent=2)+'\n')
for key in r[25]:
    print(key,*(np.round(list(r[v][key].values())[:4 if 'median' in r[v][key] else 2],5) for v in r))
def font(size,bold=False):
    return ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob('*角* W%d.ttc'%(6 if bold else 4)))),size)
pic=Image.new('RGB',(1440,1016),'#f5f6fc')
d=ImageDraw.Draw(pic)
d.rectangle([0,0,1440,85],fill='#26223d')
d.text((44,42),'小坂こよみ   /   回転途中の毛束の色',font=font(32,True),fill='white',anchor='lm')
d.text((1390,42),'通常回転    •    Cubism Core',font=font(22),fill='#ebe6ff',anchor='rm')
for j,t in enumerate([397,447,659,1179]):
    d.text((180+360*j,124),f'{t/4}°',font=font(25,True),fill='#322f55',anchor='mm')
    for k,v in enumerate([25,26]):
        x,y=360*j,158+420*k
        im=Image.open(D/f'{v}_{t}.png')
        pic.paste(im.resize((356,356),Image.Resampling.LANCZOS),(x+2,y))
        a=np.loadtxt(f'mix{v}-0.csv',delimiter=',',skiprows=1)[t-1]
        d.text((x+180,y+378),f'v{v}    混色  {int(a[1]):,} px',font=font(21,True),fill='#61418a' if k else '#5d637b',anchor='mm')
pic.save('angles.png')
