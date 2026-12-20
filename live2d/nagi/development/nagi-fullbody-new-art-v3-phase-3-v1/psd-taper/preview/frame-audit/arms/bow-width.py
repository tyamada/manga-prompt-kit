from pathlib import Path
import cv2 as cv,numpy as np,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,phase,art
def norm(p,i):
 if p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
caps=[cv.VideoCapture(str(p/'preview/psd.mp4')) for p in [d.parents[3]/'psd-sleeve-depth',d.parents[2]]]
import csv
for cap in caps:cap.set(cv.CAP_PROP_POS_FRAMES,225)
pics=[norm(refs[225][0][1],225)]+[cap.read()[1][80:,:640] for cap in caps]
table=[['Y','原画','前版','今回']]
for y in range(414,490):
 line=[y]
 for im in pics:
    v=cv.cvtColor(im,cv.COLOR_BGR2GRAY)[y]
    # Bracket the contiguous light fabric by dark skirt, hair or bright background.
    low=np.where(v[327:375]<123)[0]
    high=np.where((v[375:429]<123)|(v[375:429]>235))[0]
    line.append(375+high.min()-(327+low.max())-1 if len(low) and len(high) else '')
 table.append(line)
with (d/'bow-width.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(table)
for y in [421,450,462,478,484]:print(y,np.nanmedian(np.array([[n if n!="" else np.nan for n in row] for row in table[y-415:y-410]],float),axis=0))

from PIL import Image,ImageDraw,ImageFont
views=[]
for k,(pic,title) in enumerate(zip(pics,['原画','前版','今回'])):
 tile=cv.resize(pic[380:510,320:444],(372,390),interpolation=cv.INTER_CUBIC)
 for y in (421,450,478):
    v=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)[y]
    l=327+np.where(v[327:375]<123)[0].max()+1
    r=375+np.where((v[375:429]<123)|(v[375:429]>235))[0].min()-1
    yy=(y-380)*3+1
    cv.line(tile,((l-320)*3+1,yy),((r-320)*3+1,yy),(44,195,78),2,cv.LINE_AA)
    txt=int(np.nanmedian([float(row[k+1])for row in table[y-415:y-410] if row[k+1]!='']))
    cv.putText(tile,f'{txt} px',(10,yy+6),0,.53,(235,250,240),1,cv.LINE_AA)
 canvas=Image.new('RGB',(372,434),'#20283a')
 canvas.paste(Image.fromarray(tile[:,:,::-1]),(0,44))
 ImageDraw.Draw(canvas).text((12,7),title+'　お礼 0.900秒',font=ImageFont.truetype('meiryo.ttc',19),fill='white')
 views.append(np.asarray(canvas)[:,:,::-1])
assert cv.imwrite(str(d/'bow-width.png'),np.hstack(views))
