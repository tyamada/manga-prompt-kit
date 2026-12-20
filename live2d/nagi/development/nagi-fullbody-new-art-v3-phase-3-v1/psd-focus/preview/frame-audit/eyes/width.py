from pathlib import Path
import csv,sys,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
sys.path.insert(0,str(dst.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,art,target
def norm(p):
 if p==idle:
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,4),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
cap=cv.VideoCapture(str(Path(sys.argv[1])/'psd.mp4'))
for i in range(398):assert cap.grab()
frames={i:cap.read()[1][80:,:640]for i in range(398,495)}
cap.release()
pairs=[(i,label,norm(p),frames[i]) for i in frames if i in refs for label,p in refs[i]]

ends=np.array([[204,316,408,517,772,884,976,1085],[209,315,405,513,769,878,971,1079],[200,301,390,495,758,866,959,1069],[195,297,380,491,757,852,942,1054],[180,279,366,475,743,834,927,1041],[171,257,336,449,729,812,896,1010],[145,228,314,430,719,797,879,996],[137,216,306,428,719,797,879,996],[146,217,291,411,714,781,856,975],[142,204,281,399,710,776,848,968],[144,207,282,400,710,776,848,968],[157,225,295,417,714,781,857,976],[153,232,317,434,719,797,879,996],[191,280,361,473,740,828,922,1033],[191,295,378,491,750,856,952,1058],[197,305,391,503,758,866,960,1069],[202,302,391,499,767,874,969,1075],[213,313,408,510,772,884,976,1085],[245,346,442,537,786,902,996,1094],[237,340,433,532,796,909,1006,1101],[242,353,443,537,806,922,1013,1104],[242,355,444,541,815,934,1021,1106],[257,365,456,543,841,959,1037,1114],[269,375,460,546,861,981,1058,1126],[343,457,534,592,861,981,1058,1126],[311,425,508,573,890,1010,1079,1138],[318,445,524,581,898,1018,1083,1140],[318,450,529,584,898,1018,1083,1140],[314,442,522,580,890,1010,1079,1138],[306,421,503,571,870,990,1062,1127],[270,392,473,556,851,968,1046,1118],[252,355,452,542,825,941,1023,1108],[228,344,435,534,804,918,1010,1100],[225,343,433,531,789,903,999,1095],[223,335,429,525,781,891,987,1088],[232,341,436,531,775,884,978,1082],[204,316,408,517,772,884,976,1085]]).reshape(-1,2,2,2)
assert len(pairs)==len(ends)
rows=[['F','動作秒','原画','画面側','原画始X','終X','モデル始X','終X','原画幅','モデル幅','差']]
font=ImageFont.truetype('meiryob.ttc',17)
def grid(ids,name,record=False):
 board=Image.new('RGB',(1210,len(ids)*180+40),'#142538')
 pen=ImageDraw.Draw(board)
 pen.text((70,4),'原画　上まぶたの見える幅（px）',font=font,fill='white')
 pen.text((638,4),'フェーズ3 v1　おじぎ・目幅再調整版',font=font,fill='#81e9dd')
 for j,idx in enumerate(ids):
    i,label,x,y=pairs[idx]
    top=j*180+40
    pen.text((4,top+48),f'F{i}\n{(i-398)/30:.3f}s',font=font,fill='white')
    for col,pic in enumerate([x,y]):
        left=70+col*568
        board.paste(Image.fromarray(pic[125:161,250:390,::-1]).resize((560,144),0),(left,top))
    for side,pts in enumerate(ends[idx].transpose(1,0,2)):
        w=[int((e-a+2)//4) for a,e in pts]
        if record:rows.append([i,round((i-398)/30,3),label,'左右'[side],*(((pts-[[70],[638]])/4+250).flatten()),*w,w[1]-w[0]])
        for c,(a,e) in enumerate(pts):
            h=top+148
            color=['#ffce78','#81e9dd'][c]
            pen.line((a,h,e,h),fill=color,width=2)
            for k in [a,e]:pen.line((k,h-5,k,h+4),fill=color,width=2)
            pen.text(((a+e)/2,h+2),str(w[c]),anchor='mt',fill=color,font=font)
 board.save(dst/name)
for j in range(5):grid(range(j*8,min(len(pairs),j*8+8)),f'page-{j+1}.png',True)
grid([k for k,t in enumerate(pairs) if t[0] in (398,421,465,468)],'eyes.png')
with (dst/'width.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
for r in rows[1::2]:print(r[0],r[2],r[-3:],rows[rows.index(r)+1][-3:])

with (dst.parents[3]/'psd-dip/preview/frame-audit/eyes/width.csv').open(encoding='utf-8-sig') as f:old=list(csv.reader(f))[1:]
for k in (0,1):
 print('mean absolute',k,np.mean([abs(int(x[-1])) for x in old[k::2]]),np.mean([abs(x[-1]) for x in rows[1+k::2]]))
