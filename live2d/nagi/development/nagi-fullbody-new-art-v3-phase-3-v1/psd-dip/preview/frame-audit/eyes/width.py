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

ends=np.array([[204,316,408,517,772,884,976,1085],[209,315,405,513,769,880,972,1081],[200,301,390,495,760,867,960,1069],[195,297,380,491,754,850,943,1053],[180,279,366,475,749,834,926,1040],[171,257,336,449,735,808,896,1013],[145,228,314,430,726,794,877,996],[137,216,306,428,726,794,877,996],[146,217,291,411,718,779,854,977],[142,204,281,399,716,773,849,967],[144,207,282,400,716,773,849,967],[157,225,295,417,719,777,857,976],[153,232,317,434,727,794,876,995],[191,280,361,473,746,830,921,1032],[191,295,378,491,759,857,950,1058],[197,305,391,503,766,868,957,1070],[202,302,391,499,767,876,966,1078],[213,313,408,510,775,882,978,1082],[245,346,442,537,788,902,995,1092],[237,340,433,532,796,915,1003,1096],[242,353,443,537,802,924,1012,1100],[242,355,444,541,807,937,1021,1106],[257,365,456,543,822,962,1040,1114],[269,375,460,546,841,989,1056,1124],[343,457,534,592,841,989,1056,1124],[311,425,508,573,858,1018,1077,1136],[318,445,524,581,865,1026,1081,1139],[318,450,529,584,865,1026,1081,1139],[314,442,522,580,859,1019,1077,1136],[306,421,503,571,845,996,1061,1127],[270,392,473,556,833,975,1046,1118],[252,355,452,542,812,945,1025,1106],[228,344,435,534,795,919,1008,1098],[225,343,433,531,786,907,997,1093],[223,335,429,525,778,892,985,1088],[232,341,436,531,775,883,978,1084],[204,316,408,517,772,884,976,1085]]).reshape(-1,2,2,2)
assert len(pairs)==len(ends)
rows=[['F','動作秒','原画','画面側','原画始X','終X','モデル始X','終X','原画幅','モデル幅','差']]
font=ImageFont.truetype('meiryob.ttc',17)
def grid(ids,name,record=False):
 board=Image.new('RGB',(1210,len(ids)*180+40),'#142538')
 pen=ImageDraw.Draw(board)
 pen.text((70,4),'原画　上まぶたの見える幅（px）',font=font,fill='white')
 pen.text((638,4),'フェーズ3 v1　おじぎ調整版',font=font,fill='#81e9dd')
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
grid([k for k,t in enumerate(pairs) if t[0] in (398,421,448,468)],'eyes.png')
with (dst/'width.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
for r in rows[1::2]:print(r[0],r[2],r[-3:],rows[rows.index(r)+1][-3:])
