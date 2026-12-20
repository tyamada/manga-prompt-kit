from scan import *
from PIL import Image,ImageDraw,ImageFont
dst=out/'shape'
dst.mkdir(exist_ok=True)
groups={
 'wave':([39,47,54,61,67,73,80],(280,280),2),
 'explain':([116,125,132,141,151,165],(282,220),2),
 'both':([214,235,261,310,355],(482,290),1),
 'turn':([413,421,433,457,468,478],(206,208),2)}
def hand(im):
 b,g,r=im[:575,:270].astype(int).transpose(2,0,1)
 m=np.uint8((r-g>15)&(r-b>20)&(r>150));m[:110]=0;m[:337,246:]=0
 _,labels,st,cent=cv.connectedComponentsWithStats(m)
 j=1+st[1:,4].argmax()
 points=np.array(np.where(labels==j)[::-1]).T
 eig,ax=np.linalg.eigh(np.cov(points.T))
 return *cent[j],st[j,4],np.degrees(np.arctan2(*ax[::-1,1]))%180,*np.ptp(points@ax,axis=0)
rows=[['F','秒','原画','x','y','面積','長軸角','短軸幅','長軸長','動画x','動画y','動画面積','動画長軸角','動画短軸幅','動画長軸長','軸角度差']]
pairs={}
cap=cv.VideoCapture(str(out.parent/'psd.mp4'))
for i in range(495):
 assert cap.grab()
 if i not in refs or (i>189 and not any(i in group[0] for group in groups.values())):continue
 video=cap.retrieve()[1][80:,:640]
 for k,(label,p) in enumerate(refs[i]):
    a=norm(p,phase(i))
    if not k:pairs[i]=(a,video)
    if i<=189:
        h,v=map(hand,(a,video))
        rows.append([i,'%.3f'%(i/30),label,*np.round([*h,*v,abs((h[3]-v[3]+90)%180-90)],1)])
with (dst/'axis.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
font=ImageFont.truetype('meiryo.ttc',17)
for name,(ids,(width,height),scale) in groups.items():
 W,H=width*scale,height*scale
 sheet=Image.new('RGB',(2*W+4,(H+34)*len(ids)),'#1d2638')
 pen=ImageDraw.Draw(sheet)
 for n,i in enumerate(ids):
    a,v=pairs[i]
    x,y=(218,30) if name=='turn' else (79,319) if name=='both' else (0,int(np.clip((hand(a)[1]+hand(v)[1])/2-height*(.29 if i in (61,67) else .56),110,605-height)))
    for c,img in enumerate((a,v)):
        left,top=c*(W+4),n*(H+34)
        title='修正後' if c else '原画　'+refs[i][0][0]
        pen.text((left+6,top+4),f'F{i}　{i/30:.3f}秒　{title}',fill='#9fe9dd' if c else 'white',font=font)
        crop=img[y:y+height,x:x+width,::-1]
        sheet.paste(Image.fromarray(crop).resize((W,H),Image.Resampling.NEAREST),(left,top+34))
 sheet.save(dst/(name+'.png'))
 if name in ('wave','turn','explain'):
    selected={'wave':[61,67],'turn':[421,468],'explain':[132,141]}[name]
    brief=Image.new('RGB', (2*W+4,2*(H+34)))
    for j,i in enumerate(selected):
        y=ids.index(i)*(H+34)
        brief.paste(sheet.crop((0,y,2*W+4,y+H+34)),(0,j*(H+34)))
    brief.save(dst/(name+'-detail.png'))
