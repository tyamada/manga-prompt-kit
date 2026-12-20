"""Fixed cross-sections to supplement the moving axis near folds."""
from pathlib import Path
import sys,csv,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,phase,art
def norm(p,i):
    if p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
        x=cv.imread(str(p),-1).astype(float)
        return np.uint8(np.rint(x[:,:,:3]*x[:,:,3:]/255+np.array([248,245,244])*(1-x[:,:,3:]/255)))
    return cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
caps=[cv.VideoCapture(str(p/'preview/psd.mp4')) for p in [d.parents[3]/'psd-arm-space',d.parents[2]]]
rows=[['F','原画','断面','座標','原画幅','前版幅','今回幅']]
blocks=[]
for i in [46,47,130]:
    for c in caps:c.set(cv.CAP_PROP_POS_FRAMES,i)
    videos=[c.read()[1][80:,:640] for c in caps]
    for label,p in refs[i]:
        pics=[norm(p,i)]+videos
        panels=[]
        for pic in pics:
            im=pic[281:415,133:275].copy()
            b,g,r=pic.astype(np.int16).transpose(2,0,1)
            fabric=(b>118)&(b-g>6)&(b-r>=0)
            if i==130:fabric=fabric.T
            mask=cv.morphologyEx(np.uint8(fabric),cv.MORPH_CLOSE,np.ones((1,5),np.uint8))
            widths=[]
            for k,loc in enumerate(([211,221,231] if i==130 else [341,358,374])):
                start,end,anchor=(280,407,355) if i==130 else (142,250,199)
                a=np.flatnonzero(mask[loc-2:loc+3,start:end].sum(axis=0)>=3)+start
                spans=[v for v in np.split(a,np.where(np.diff(a)>1)[0]+1) if len(v)>5 and v[0]<=anchor<=v[-1]]
                if spans:
                    x,y=map(int,[spans[0][0],spans[0][-1]])
                    widths.append(y-x+1)
                    def pt(t):return (loc-133,t-281) if i==130 else (t-133,loc-281)
                    cv.line(im,pt(x),pt(y),(81,185,28),1)
                else:widths.append('')
            panels.append((im,widths))
        for j,pos in enumerate([211,221,231] if i==130 else [341,358,374]):
            rows.append([i,label,'X' if i==130 else 'Y',pos,*[q[j] for _,q in panels]])
        blocks.append((i,label,panels))
canvas=Image.new('RGB',(900,88+330*len(blocks)),'#142237')
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('meiryo.ttc',19)
draw.text((18,12),'同じ位置で測った袖の幅（px）　　原画　／　前版　／　今回',font=font)
draw.text((18,46),'緑は測定範囲。布の重なり・影・しわを含む。',fill='#bed5ed',font=font)
for j,(i,label,panels) in enumerate(blocks):
    y=86+j*330
    draw.text((15,y),f'F{i}    {label}',font=font)
    for k,(im,w) in enumerate(panels):
        canvas.paste(Image.fromarray(im[:,:,::-1]).resize((284,268)),(12+296*k,y+28))
        draw.text((17+296*k,y+296),'   /   '.join(str(v or '—') for v in w),font=font)
canvas.save(d/'cloth.png')
with (d/'cloth.csv').open('w',newline='',encoding='utf-8-sig')as f:csv.writer(f,lineterminator='\n').writerows(rows)
