# Coordinates picked on the same 640 x 1024 panel. Each pair: art, video.
# Shoulder centre, elbow bend, cuff opening, longest visible finger tip
arms={
(47,'左'):((249,261,194,338,204,389,215,461),(251, 262, 194, 339, 205, 391, 216, 467)),
(54,'左'):((249,260,211,338,141,325,75,316),(251, 261, 211, 339, 140, 326, 65, 303)),
(61,'左'):((249,260,223,345,206,269,199,184),(251, 261, 223, 346, 206, 270, 210, 188)),
(67,'左'):((249,261,234,371,208,325,155,274),(251, 261, 234, 373, 208, 326, 156, 267)),
(73,'左'):((244,260,226,379,118,349,35,348),(251, 261, 227, 380, 118, 351, 38, 343)),
(80,'左'):((245,263,218,391,92,433,24,473),(250, 262, 217, 383, 94, 426, 26, 468)),
(125,'左'):((251,260,221,357,167,407,114,455),(245, 264, 220, 357, 166, 406, 105, 454)),
(132,'左'):((251,261,229,355,202,362,165,392),(244, 264, 229, 350, 199, 357, 166, 407)),
(141,'左'):((251,260,241,380,211,374,141,393),(244, 264, 241, 381, 210, 374, 137, 385)),
(151,'左'):((251,260,241,379,209,374,132,391),(244, 264, 241, 380, 208, 374, 136, 388)),
(165,'左'):((250,260,235,374,185,416,154,500),(244, 263, 236, 375, 186, 417, 155, 489)),
(235,'左'):((255,279,264,405,275,500,284,572),(250,285,259,414,278,503,289,571)),
(235,'右'):((390,279,373,405,362,500,351,572),(389,285,379,414,363,502,352,570)),
(310,'左'):((237,263,230,390,201,515,201,590),(226,265,222,390,205,523,204,598)),
(310,'右'):((382,263,391,390,417,517,418,590),(382,265,391,390,416,523,418,598)),
(355,'左'):((267,263,254,390,222,522,218,595),(260,265,249,390,219,522,215,598)),
(355,'右'):((401,263,419,390,445,522,445,595),(410,265,420,390,441,522,445,598))}
# bounding edges x0 y0 x1 y1: left/right eye, left/right brow, nose, mouth
faces={
413:(((276,143,297,153),(317,142,344,153),(281,132,293,135),(317,131,341,134),(299,161,302,170),(303,180,312,182)),
     ((274, 143, 292, 154), (314, 142, 342, 154), (282, 132, 294, 135), (315, 130, 340, 133), (294, 162, 297, 171), (296, 180, 307, 183))),
421:(((268,143,284,151),(303,143,331,152),(273,130,282,133),(306,130,329,132),(282,159,287,171),(290,180,299,182)),
     ((269, 143, 284, 153), (303, 142, 332, 153), (273, 131, 288, 135), (308, 129, 336, 132), (282, 161, 286, 171), (287, 180, 296, 182))),
457:(((293,142,321,153),(343,143,367,154),(299,131,321,134),(344,130,364,133),(336,161,338,169),(327,180,340,182)),
     ((306, 141, 338, 153), (357, 142, 372, 152), (308, 127, 332, 131), (354, 129, 370, 132), (353, 160, 356, 169), (343, 178, 355, 181))),
468:(((311,142,344,153),(363,143,377,153),(323,130,345,133),(362,129,377,133),(360,159,365,169),(348,179,361,181)),
     ((311, 141, 344, 153), (361, 142, 375, 152), (315, 127, 342, 131), (358, 130, 373, 132), (360, 160, 363, 169), (349, 178, 360, 181)))}
from scan import *
from PIL import Image, ImageDraw, ImageFont
root=out/'anatomy'
root.mkdir(exist_ok=True)
font=ImageFont.truetype('meiryo.ttc',16)
def save(name,rows):
 with (root/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
ids=set(i for i,_ in arms)|set(faces)|{433,478}
cap=cv.VideoCapture(str(out.parent/'psd.mp4'))
imgs={}
for i in range(max(ids)+1):
 assert cap.grab()
 if i in ids:imgs[i]=(norm(refs[i][0][1],phase(i)),cap.retrieve()[1][80:,:640])
def sheet(name,fs,rect,scale,draw):
 l,t,r,b=rect
 W,H=(r-l)*scale,(b-t)*scale
 tile=Image.new('RGB',(2*W+4,(H+38)*len(fs)),'#152339')
 for j,i in enumerate(fs):
    for k,a in enumerate(imgs[i]):
        x,y=k*(W+4),j*(H+38)
        box=Image.fromarray(a[t:b,l:r,::-1]).resize((W,H),Image.Resampling.NEAREST)
        draw(i,k,box,lambda X,Y:((X-l)*scale,(Y-t)*scale),scale)
        tile.paste(box,(x,y+38))
        label='修正後' if k else '原画　'+refs[i][0][0]
        ImageDraw.Draw(tile).text((x+8,y+7),f'{i/30:.3f}秒　F{i}　{label}',font=font,fill='#a5ead6' if k else 'white')
 tile.save(root/name)
# Refine the tip on the connected hand near the marked finger.
for (i,side),pair in arms.items():
 refined=[]
 for k,im in enumerate(imgs[i]):
    x,y,u,v=pair[k][-4:]
    b,g,r=im.astype(int).transpose(2,0,1)
    yy,xx=np.where((r>152)&(r-g>15)&(r-b>20))
    near=((xx-u)**2+(yy-v)**2<12**2)&(yy<(577 if i==235 else 1024))
    xx,yy=xx[near],yy[near]
    d=(xx-x)**2+(yy-y)**2
    ix=np.argsort(d)[-4:]
    refined.append((*pair[k][:-2],round(xx[ix].mean()),round(yy[ix].mean())))
 arms[i,side]=tuple(refined)
def skeleton(i,k,img,p,s):
 d=ImageDraw.Draw(img)
 for side in ['左','右']:
    if (i,side) not in arms:continue
    a=np.array(arms[i,side][k]).reshape(-1,2)
    for j,c in enumerate(['#d4492a','#1962c9','#05906a']):
        d.line([p(*a[j]),p(*a[j+1])],c,2)
    for pt in a:
        x,y=p(*pt)
        d.ellipse((x-3,y-3,x+3,y+3),'white','#152339')
def boxes(i,k,img,p,s):
 d=ImageDraw.Draw(img)
 for j,(x,y,r,b) in enumerate(faces[i][k]):
    d.rectangle([p(x,y),p(r,b)],outline=['#0eb082','#ce4931','#1360c9','#a552b6'][j//2 if j<4 else j-2],width=1)
for name,fs,rect,scale in [('wave',[47,54,61,67,73,80],(0,168,290,502),2),('explain',[125,132,141,151,165],(74,216,296,514),2),('both',[235,310,355],(160,220,480,610),2)]:
 sheet(name+'.png',fs,rect,scale,skeleton)
sheet('features.png',list(faces),(257,118,386,189),5,boxes)
sheet('focus.png',[61,132,141],(70,170,293,426),2,skeleton)
a=[['F','秒','側','部位','原画起点x','y','終点x','y','角度','投影長','動画起点x','y','終点x','y','角度','投影長','角度差絶対値','長さ差']]
for (i,side),pair in arms.items():
 for j,part in enumerate(['上腕','前腕','手']):
    row=[i,'%.3f'%(i/30),side,part]
    for pts in pair:
        x,y,u,v=pts[2*j:2*j+4]
        row.extend([x,y,u,v,round(float(np.degrees(np.arctan2(v-y,u-x))%360),1),round(float(np.hypot(v-y,u-x)),1)])
    a.append([*row,round(abs((row[14]-row[8]+180)%360-180),1),round(row[15]-row[9],1)])
save('arm.csv',a)
f=[['F','秒','対象','原画中心x','y','幅','高さ','動画中心x','y','幅','高さ','中心差x','y','幅差','高さ差']]
for i,(orig,after) in faces.items():
 for name,old,new in zip(['画面左目','画面右目','画面左眉','画面右眉','鼻','口'],orig,after):
    def dim(x,y,r,b):return np.array([(x+r)/2,(y+b)/2,r-x,b-y])
    d,e=dim(*old),dim(*new)
    f.append([i,'%.3f'%(i/30),name,*d,*e,*(e-d)])
save('face.csv',f)
def bands(img,y):
 # Ignore short isolated strokes.
 p=np.flatnonzero(img[y,:,2]<150)
 runs=[seg for seg in np.split(p,np.flatnonzero(np.diff(p)>1)+1) if len(seg)>=3]
 return int(runs[0][0]),int(runs[-1][-1])
def cheek(img,y):
 p=np.flatnonzero(img[y,255:390,2]>160)+255
 m=max(np.split(p,np.flatnonzero(np.diff(p)>1)+1),key=len)
 return int(m[0]),int(m[-1])
h=[['F','秒','範囲','高さy','原画左','原画右','動画左','動画右','差左','差右']]
for i in sorted(v for v in imgs if v>=398):
 for label,levels,func in [('髪外縁',[80,100,125,140,155,165,185,200,220,365,395],bands),('頬の明部',[155,160,165,170,175],cheek)]:
    for y in levels:
        if i==478 and y>=350:continue
        (x,r),(u,v)=[func(img,y)for img in imgs[i]]
        h.append([i,'%.3f'%(i/30),label,y,x,r,u,v,u-x,v-r])
save('outline.csv',h)
marks={421:[[(310,66),(288,150),(296,201)],[(310,62),(286,152),(298,201)]],
       468:[[(340,68),(347,149),(353,200)],[(335,62),(341,150),(349,198)]]}
save('marks.csv',[['F','部位','原画x','原画y','動画x','動画y']]+[[i,label,*a,*b]for i,(art,video)in marks.items() for label,a,b in zip(['分け目','中央前髪先','顎先'],art,video)])
def overlay(i,k,img,p,s):
 # Compare at the same coordinates. Rows show sampled tracks on top of the video.
 if k==0:return
 d=ImageDraw.Draw(img)
 for j,source in enumerate(imgs[i]):
    for X,Y in marks[i][j]:
        x,y=p(X,Y)
        d.ellipse((x-5,y-5,x+5,y+5),outline=['#fa6634','#16dedf'][j],width=2)
    for func,lo,hi in [(bands,56,226),(cheek,155,176)]:
        for side in range(2):
            d.line([p(func(source,y)[side],y)for y in range(lo,hi)],['#fa6634','#16dedf'][j],width=2)
sheet('contours.png',[421,468],(218,35,420,232),3,overlay)
sheet('hair.png',[413,421,433,457,468,478],(179,42,465,409),2,lambda *args:None)
sheet('length.png',[421,468],(179,42,465,409),2,lambda *args:None)
with (root/'tables.md').open('w',encoding='utf8') as file:
 def line(*fields):print('| '+' | '.join(str(x) for x in fields)+' |',file=file)
 print('# 遠近調整版の計測一覧\n\n[比較所見と測定方法](../README.md)\n\n## 腕の方向と投影長\n\n各欄は原画 → 修正後。角度は右向き0°から時計回り、長さはpx。\n',file=file)
 line('秒','側','上腕°','前腕°','手°','上腕長','前腕長','手の長さ')
 line(*(['---']*8))
 for j in range(1,len(a),3):
    line(a[j][1],a[j][2],*[f'{r[k]} → {r[k+6]}'for k in (8,9) for r in a[j:j+3]])
 print('\n## 顔の可視範囲\n\n各欄は原画 → 修正後。上端からの中心高はy、左端からの位置はx。単位はpx。\n',file=file)
 line('秒','部位','中心x','中心y','幅','高さ')
 line(*(['---']*6))
 for row in f[1:]:
    line(row[1],row[2],*[f'{row[k]:g} → {row[k+4]:g}' for k in range(3,7)])
