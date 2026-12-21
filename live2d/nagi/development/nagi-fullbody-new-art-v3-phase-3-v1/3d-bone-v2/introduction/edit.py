"""Two landscape edits from the same Cubism frames and original VOICEVOX track."""
from render import *
import cv2 as cv,csv,re,math
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv.setNumThreads(2)
w=Path(sys.argv[1])
ff=sys.argv[2]
stride=1280*2048
count=(w/'core.raw').stat().st_size//(5*stride)
buf=np.memmap(w/'core.raw','uint8','r',shape=(count,5*stride))
names=(w/'ids.txt').read_text().splitlines()
assert len(names)==242
idx=timeline()
root=here.parents[1]/'psd-arm-fold/preview/frame-audit/arms/ray-fit'
def bones(name,col,n):
 with (root/(name+'.csv')).open(encoding='utf-8-sig') as f:
    return np.array([r[col:col+3] for r in list(csv.reader(f))[1:]],float).reshape(567,2,n,3)
pts=bones('motion',6,5)
digits=bones('fingers',5,5)
joints=bones('segments',7,14)
navy='#102f46';teal='#097979';mint='#86ead5';gold='#ffbc61';paper='#fffdf6'
def rgb(s):return tuple(bytes.fromhex(s[1:]))
def color(i,s):
 for pattern,c in [('Thumb|Index|Middle|Ring|Little',['#ffae47','#ff8069','#ffca71','#fd9273','#ffb055'][i%5]),('Hand|Palm|Offer|Thanks|Relax','#ffb954'),('Cuff','#3474bd'),('Forearm|Wrist','#46c3ee'),('Sleeve|Shoulder|Elbow|CapGuard','#2ed5ae'),('Face|Skin|Ear|Neck','#ffd9bf'),('Iris|Lash|Lid|Brow|Lip|Nose','#492b56'),('Ribbon|Knot','#ec5369')]:
    if re.search(pattern,s):return rgb(c)
 return rgb(['#647ad2','#987cce','#3a96ba','#6977b7','#81b0f1','#9d9cef','#529ea7'][i%7])
lut=np.array([(0,0,0)]+[color(i,s) for i,s in enumerate(names)],'uint8')
@lru_cache(None)
def font(sz,style):
 f=ImageFont.truetype({'jp':'NotoSansJP-VF.ttf','name':'NotoSerifJP-VF.ttf','it':'georgiai.ttf','en':'bahnschrift.ttf'}[style],sz)
 if style in ('jp','name'):f.set_variation_by_axes([700])
 return f
def txt(g,x,y,t,sz,c=navy,style='jp',a='lm'):
 f=font(sz,style)
 g.text((x,y),t,font=f,fill=c,anchor=a)
def star(g,x,y,r,c):
 g.polygon([(x+r*a,y+r*b) for a,b in [(0,-1),(.19,-.22),(.8,0),(.18,.21),(0,1),(-.18,.21),(-.8,0),(-.18,-.22)]],fill=c)
starts=[0,415,556,688,820,955,N]
titles=['瀬尾 凪','あいさつ','説明','お礼','左右の重心移動','表情と視線']
en=['Nagi Seo','Wave','Present','Bow','Weight shift','Look around']
sub=['ためし部の、瀬尾凪です。','部では、試したことを記録しています。','うまくいったところも、引っかかったところも、','あとで見返せるように。','じゃあ、続きを見ていこうか。','あいさつでは、右手を上げて、軽く振ります。','説明するときは、手のひらを上に返します。','お礼では、頭と上半身を軽く下げます。','足をつけたまま、重心を左右に移します。','顔の向きに加えて、視線やまばたきも動かせます。']
cues=[0,85,180,276,332]+starts[1:-1]
@lru_cache(24)
def plate(compare,k,m):
 im=Image.new('RGB',(1920,1080),navy)
 g=ImageDraw.Draw(im)
 if not compare:
    for y in range(947):
        g.line((0,y,1920,y),tuple(round(a+(b-a)*y/947) for a,b in zip((239,255,248),(120,211,215))))
    g=ImageDraw.Draw(im,'RGBA')
    for i,l in [(330,100),(540,320),(985,62),(1485,150)]:
        g.polygon([(i,0),(i+l,0),(i+l-520,947),(i-520,947)],(255,255,255,67))
    g.ellipse((468,69,1168,769),(255,255,243,152))
    g.ellipse((952,155,1049,252),(255,217,145,235))
    for y,shade in [(664,'#75c8cf'),(702,'#b3ece4'),(735,'#f8f8ea'),(786,'#fffdf7')]:
        g.polygon([(x,y+17*math.sin(x/143+y/80)) for x in range(0,1280,4)]+[(1280,947),(0,947)],shade)
    for i in range(80):
        x=i*137%1160;y=678+i*53%54
        g.line((x,y,x+12+i%46,y),(255,255,255,153),3)
    for i in range(14,0,-1):g.ellipse((810-i*14,883-i*1.6,810+i*14,883+i*1.6),(20,94,114,6))
    g.ellipse((1114,-160,2574,1380),'#edf7ee',outline='white',width=9)
    g.ellipse((1156,-113,2532,1333),outline='#acdcd8',width=2)
    for x,y,r in [(1060,362,23),(1092,321,10),(510,532,19),(1286,177,18),(1790,311,23),(447,287,14)]:
        star(g,x,y,r,'#ffb24f' if x%3 else 'white')
    txt(g,76,88,'Live2D    /    3Dボーン v2',32,teal)
    txt(g,77,151,'瀬尾 凪   ｜   全身モデル' if k else 'ためし部   ｜   全身モデル',29)
    txt(g,75,351,'M O T I O N    %02d'%k if k else 'P R O F I L E',28,teal,'en')
    g.line((78,392,390,392),teal,2)
    star(g,406,392,12,'#ed9540')
    txt(g,65,475,titles[k],66 if k==4 else 97,navy,'name')
    txt(g,76,587,en[k],61,teal,'it')
    txt(g,77,876,'VOICEVOX：波音リツ',26,teal)
 else:
    g.rectangle((0,0,1919,944),'#0c263a')
    for x in range(0,640,32):g.line((x,151,x,944),'#17384c')
    for y in range(151,944,32):g.line((0,y,639,y),'#17384c')
    g.rectangle((641,151,1278,944),'#d8ebe7')
    g.rectangle((1281,151,1920,944),'#fffaf1')
    txt(g,43,44,'瀬尾 凪    /    3Dボーン v2',31,paper)
    txt(g,960,44,titles[k] if k else '自己紹介',34,gold,'jp','mm')
    txt(g,1875,44,'VOICEVOX：波音リツ',24,mint,'jp','rm')
    for j,s in enumerate(['3Dボーン  ｜  腕・指','Live2D  ｜  パーツ分割','Live2D  ｜  完成表示']):
        txt(g,320+640*j,108,s,30,mint,'jp','mm')
    for j,(s,c) in enumerate(zip(['上腕','前腕','手・指'],['#2ed5ae','#46c3ee','#ffb954'])):
        x=126+j*142;g.ellipse((x,890,x+22,912),c);txt(g,x+32,900,s,22,paper)
    txt(g,28,190,'正面',22,mint)
    txt(g,28,619,'真上',22,mint)
    txt(g,28,824,'↓ 手前',21,gold)
    g.line((28,582,610,582),'#477386',2)
 g.rectangle((0,945,1920,1080),navy)
 txt(g,960,1007,sub[m],43,paper,'jp','mm')
 return np.array(im)
def drawbones(pic,i):
 for top in [False,True]:
    def project(p):
        x,y,z=p
        return (round(320+(x-320)*(.71 if top else .96)),round(632+z*.71 if top else 176+(y-190)*.92))
    def line(a,b,col,r):
        cv.line(pic,project(a),project(b),col,r,cv.LINE_AA)
    line(*pts[i,:,0],(118,162,180),5)
    for side in [1,0]:
        arm=pts[i,side]
        for n,c in enumerate(['#2ed5ae','#46c3ee','#ffb954']):
            line(arm[n],arm[n+1],rgb(c),9 if not top else 6)
        for a in arm[:3]:
            cv.circle(pic,project(a),9,(248,255,245),-1,cv.LINE_AA)
            cv.circle(pic,project(a),5,rgb(navy),-1,cv.LINE_AA)
        for j,(a,b) in enumerate([(0,2),(2,5),(5,8),(8,11),(11,14)]):
            p=digits[i,side,j]
            line(arm[2],p,rgb(gold),3)
            for end in joints[i,side,a:b]:
                line(p,end,rgb(gold),3)
                cv.circle(pic,project(end),2,rgb(paper),-1,cv.LINE_AA)
                p=end
def paste(dest,rgba,scale,center,top,ids=None):
 h,b=dest.shape[:2]
 mat=np.float32([[scale,0,b/2-center*scale],[0,scale,-top*scale]])
 layer=cv.warpAffine(rgba,mat,(b,h))
 if ids is not None:
    labels=cv.warpAffine(ids,mat,(b,h),flags=cv.INTER_NEAREST)
    fill=lut[labels]
    edge=(labels!=cv.erode(labels,None))|(labels!=cv.dilate(labels,None))
    fill[edge]=(29,55,80)
    layer[:,:,:3]=cv.addWeighted(fill,.81,layer[:,:,:3],.19,0)
    layer[:,:,3]=np.where(labels==0,layer[:,:,3],255)
    layer[:,:,:3][labels==0]=0
 inv=cv.cvtColor(255-layer[:,:,3],cv.COLOR_GRAY2RGB)
 dest[:]=cv.add(cv.multiply(dest,inv,scale=1/255),layer[:,:,:3])
def frame(i):
 k=np.searchsorted(starts,i,side='right')-1
 m=np.searchsorted(cues,i,side='right')-1
 rgba=buf[i,:4*stride].reshape(2048,1280,4)
 ids=buf[i,4*stride:].reshape(2048,1280)
 def ease(s):
    s=np.clip(s,0,1);return s*s*(3-2*s)
 zoom=1-ease((i-385)/30)+ease((i-933)/22)
 cx=640-111*ease((i-416)/34)*ease((555-i)/34)
 demo=plate(False,k,m).copy()
 paste(demo[:945,485:1135],rgba,.444,640,-39)
 paste(demo[:945,1135:],rgba,.79+.62*zoom,cx,24+46*zoom)
 view=plate(True,k,m).copy()
 drawbones(view,idx[i])
 for j in [1,2]:
    paste(view[151:945,640*j+1:640*j+639],rgba,.611+.61*zoom,cx,44+26*zoom,ids if j==1 else None)
 for pic in [demo,view]:
    cv.line(pic,(0,1068),(round(1919*(i+1)/N),1068),rgb(gold),6,cv.LINE_AA)
 return demo,view
if len(sys.argv)<4:
 print(count)
 for i in (490,508,598,743,872,995,1097):
    if i<count:
        Image.fromarray(cv.resize(np.vstack(frame(i)),(960,1080),interpolation=cv.INTER_AREA)).save(w/f'{i}.png')
else:
 enc=[]
 for name in ['introduction','comparison']:
    enc.append(sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r','30','-i','-','-i',voice,'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','veryfast','-threads','5','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','copy','-movflags','+faststart','-metadata','artist=こまいろ日和・校内くらし試作部 / VOICEVOX：波音リツ',here/('nagi-v2-'+name+'.mp4')],stdin=sp.PIPE))
 import time
 for i in range(N):
    if i>=count:
        while (w/'core.raw').stat().st_size<(i+1)*stride*5:time.sleep(.25)
        count=(w/'core.raw').stat().st_size//(stride*5)
        buf=np.memmap(w/'core.raw','uint8','r',shape=(count,5*stride))
    for pipe,pic in zip(enc,frame(i)):pipe.stdin.write(pic.tobytes())
 for pipe in enc:
    pipe.stdin.close()
    assert pipe.wait()==0
