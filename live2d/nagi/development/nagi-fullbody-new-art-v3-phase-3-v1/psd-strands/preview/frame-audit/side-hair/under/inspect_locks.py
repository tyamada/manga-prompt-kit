from pathlib import Path
import sys,csv,numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
w=Path(sys.argv[1])
out=Path(__file__).resolve().parent
a,s,l,b=[np.memmap(w/f'{i}.bin',dtype='uint8',mode='r',shape=(97,320,240,12))for i in range(4)]
def write(name,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
parent=out.parent
dev=out.parents[5]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,target,art
def norm(p):
 if p==idle:
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,4),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))

cap=cv.VideoCapture(str(out.parents[2]/'psd.mp4'))
for i in range(398):assert cap.grab()
frames={i:cap.read()[1][80:,:640]for i in range(398,495)}
cap.release()
import subprocess as sp
ff=sys.argv[2]
font=ImageFont.truetype('meiryo.ttc',18)
title=ImageFont.truetype('meiryo.ttc',22)
enc=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-s','1680x752','-r','30','-pix_fmt','rgb24','-i','-','-an','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'under.mp4')],stdin=sp.PIPE)
rows=[['F','通し秒','側','非表示','表示部面積','前髪本体が手前','前髪本体が出現','前髪補完が出現','顔レイヤー出現','うち肌色','耳','首','後ろ髪','他方の横髪','不透明度64未満','両方外すと顔','主束上端Y','主束下端Y','枝先Y','頬点候補','うち非表示で露出']]
def warm(rgb):
 r,g,bl=rgb.astype(int).transpose(2,0,1)
 return (r>145)&(r-bl>17)&(r>g+8)
def rgb(im):return im[:,:,:3]
for n in range(97):
 i=n+398
 normal=a[n]
 top=normal[:,:,3]
 mask1=np.isin(top,[1,2]);mask2=top==3
 board=Image.new('RGB',(1680,752),'#182436')
 pen=ImageDraw.Draw(board)
 pen.text((12,5),f'瀬尾凪　横髪補間版   /   F{i}   {i/30:.3f} 秒',font=title,fill='white')
 pen.text((620,8),'水色  顔の肌色　　紫  前髪の補完　　黄  手前の前髪　　橙  耳・首　　緑  横髪同士の重なり',font=font,fill='#c3dfec')
 js=target(i)[1]
 maps=(normal[:,:,:3]*.42).astype('uint8')
 for k,(mask,rem) in enumerate([(mask1,s[n]),(mask2,l[n])]):
    under=rem[:,:,3]
    front=(top==4)&((np.maximum(normal[:,:,4],normal[:,:,5]) if not k else normal[:,:,6])>=128)
    skin=(under==5)&warm(rgb(rem))
    maps[mask&skin]=[63,225,251]
    maps[mask&(under==9)]=[201,126,255]
    maps[mask&np.isin(under,[6,7])]=[255,138,80]
    maps[mask&np.isin(under,[1,2,3])]=[105,221,153]
    maps[front]=[255,227,60]
    for side,slice0 in enumerate([np.s_[:,:122],np.s_[:,122:]]):
        m=mask[slice0]
        def count(c):return int((m&c[slice0]).sum())
        def yrange(c):
            y=np.where(c[slice0])[0]
            return [int(y.min()+50),int(y.max()+50)] if len(y) else ['','']
        # Dark face pixels surrounded by lighter cheek skin. Include only the footprint of removed locks.
        ring=(np.arange(320)[:,None]>=106)&(np.arange(320)[:,None]<=125)
        red=rem[:,:,0]
        dots=ring&(under==5)&(red<190)&(cv.dilate(red,np.ones((3,3),'uint8')).astype(int)-red>45)
        rows.append([i,'%.3f'%(i/30),'左右'[side],['短','長'][k],int(m.sum()),int(front[slice0].sum()),count(under==4),count(under==9),count(under==5),count(skin),count(under==6),count(under==7),count(under==8),count(np.isin(under,[1,2,3])),count(rem[:,:,11]<64),count(b[n,:,:,3]==5),*yrange(top==(1 if k==0 else 3)),yrange(top==2)[1] if k==0 else '',int(dots[slice0].sum()),count(dots)])
 for col,(lab,pic) in enumerate([('通常表示',rgb(normal)),('短い横髪を非表示',rgb(s[n])),('長い横髪を非表示',rgb(l[n])),('両方を非表示',rgb(b[n])),('重なりと露出',maps)]):
    left=336*col
    pen.text((left+10,45),lab,font=font,fill='#a7f2df' if col else 'white')
    board.paste(Image.fromarray(pic[27:169,38:204]).resize((332,284),Image.Resampling.NEAREST),(left,78))
    board.paste(Image.fromarray(pic[:,35:205]).resize((199,375)),(left+65,370))
 if i in [398,421,448,468,473]:board.save(out/f'f{i}.png')
 enc.stdin.write(board.tobytes())
enc.stdin.close()
assert enc.wait()==0
write('layers.csv',rows)
for k in ['短','長']:
 data=[r for r in rows[1:]if r[3]==k]
 for j in [5,6,7,8,9,14,15,20]:
    v=np.array([r[j]for r in data]).reshape(-1,2).sum(1)
    print(k,rows[0][j],v.min(),v.max(),v.argmax()+398,sum(v>0))
def read(file):
 return list(csv.reader((parent/file).open(encoding='utf-8-sig')))[1:]
tips=read('tips.csv')
length=[['F','原画','側','原画の投影長','動画の投影長','長さ差','先端X差']]
for src,mov in zip(tips[::2],tips[1::2]):
 for side in (0,1):
    t=4+side*2
    length.append([src[0],src[1],'左右'[side],int(src[t+1])-235,int(mov[t+1])-235,int(mov[t+1])-int(src[t+1]),float(mov[t])-float(src[t])])
write('length.csv',length)
for side in '左右':
 values=np.array([r[5:]for r in length[1:] if r[2]==side and '胸上' not in r[1]])
 print(side,len(values),abs(values).mean(0),abs(values).max(0))
# Per-frame contact sheets, without video compression of the inspection views.
for first in range(398,495,10):
 ids=range(first,min(first+10,495))
 page=Image.new('RGB',(1440,len(ids)*350),'#172031')
 pen=ImageDraw.Draw(page)
 for row,i in enumerate(ids):
    ref=[(j,p)for j in target(i)[1]for _,p in refs[j]]
    left,right=ref[0],ref[-1]
    for col,(label,img) in enumerate([(f'原画 F{left[0]}',norm(left[1])[50:370,200:440,::-1]),(f'通常 F{i}  {i/30:.3f}秒',rgb(a[i-398])),('短い横髪を外す',rgb(s[i-398])),('長い横髪を外す',rgb(l[i-398])),('両方を外す',rgb(b[i-398])),(f'原画 F{right[0]}',norm(right[1])[50:370,200:440,::-1])]):
        pen.text((240*col+5,350*row+2),label,font=font,fill='#8df8ef' if col==1 else 'white')
        page.paste(Image.fromarray(img),(240*col,350*row+29))
 page.save(out/f'page-{first}.png')
