from gallery import *
from PIL import ImageDraw
board=Image.new('RGB',(1280,1070),'#f8f6f1')
draw=ImageDraw.Draw(board)
def text(x,y,s,size=21,color='#24354b'):
    draw.text((x,y),s,font=ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc',size),fill=color)
text(22,12,'小坂こよみ   /   v55     右腕の比較',28)
text(820,20,'各組の左が原画、右がモデル　単位 px',20)
for j,(name,t,box,title,note,line) in enumerate([
 ('point',1.821,(185,466,505,866),'指立て　1.821秒','袖の横幅　89.5 → 24.0',662),
 ('wave',.43,(224,274,544,674),'手振り　0.430秒','ひじ付近の横幅　125 → 101',512),
 ('gesture-present',1.14,(106,313,426,713),'手のひら返し　1.140秒','手の中心　約84 px 上へ',0),
 ('introduction',4.6583333,(185,466,505,866),'自己紹介　4.658秒','手の中心　約82 px 右、73 px 上へ',0)]):
    x=j%2*640;y=j//2*500+60
    r=next(r for r in read(name) if float(r['sec'])==t)
    text(x+16,y,title,22)
    for k,key in enumerate(['r','m']):
        im=Image.open(out/name/(key+r['id']+'.png')).crop(box)
        xy=(x+k*320,y+42)
        board.paste(im,xy,im)
        if line:
            prefix=['before','model'][k]
            start=float(r[prefix+'_sleeve_x'+str(line)])-box[0]+xy[0]
            end=start+float(r[prefix+'_width'+str(line)])
            yy=xy[1]+line-box[1]
            draw.line((start,yy,end,yy),fill='#075c76',width=3)
            for xx in (start,end):draw.line((xx,yy-7,xx,yy+7),fill='#075c76',width=3)
        else:
            side=['before','model'][k]
            xx,yy=[float(r[side+'_hand_'+axis])+xy[i]-box[i] for i,axis in enumerate('xy')]
            draw.ellipse((xx-5,yy-5,xx+5,yy+5),fill='#075c76',outline='white',width=1)
    text(x+16,y+448,note,21,'#075c76')
board.save(out/'focus.jpg',quality=95)
