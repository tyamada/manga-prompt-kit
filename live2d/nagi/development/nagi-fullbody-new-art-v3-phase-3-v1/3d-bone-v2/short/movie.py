"""Compose the 9:16 motion showcase. Source is premultiplied RGBA from core.py."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np,cv2 as cv,sys,subprocess as sp,math
cv.setNumThreads(3)
d=Path(__file__).resolve().parent
w=Path(sys.argv[1])
W,H=1080,1920
name='nagi-3d-bone-v2-short'
N=567
available=(w/'core.raw').stat().st_size//(1280*2048*4)
raw=np.memmap(w/'core.raw',dtype='uint8',mode='r',shape=(available,2048,1280,4))
ink='#14394c';teal='#137579';sun='#f3aa55';mint='#94ebda'
def font(f,size,weight=None):
 obj=ImageFont.truetype(f,size)
 if weight:obj.set_variation_by_axes([weight])
 return obj
jp=font('NotoSerifJP-VF.ttf',101,750)
goth=font('NotoSansJP-VF.ttf',39,640)
sans=font('NotoSansJP-VF.ttf',65,700)
serif=font('georgiai.ttf',102)
roman=font('georgia.ttf',32)
cap=font('bahnschrift.ttf',28)
num=font('bahnschrift.ttf',34)
def txt(draw,x,y,t,f,color,anchor='lm'):
 draw.text((x,y),t,font=f,fill=color,anchor=anchor)
def spaced(draw,x,y,t,f,color,gap):
 for char in t:
    txt(draw,x,y,char,f,color);x+=f.getlength(char)+gap
def star(draw,x,y,r,c):
 draw.polygon([(x+r*a,y+r*b) for a,b in [(0,-1),(.19,-.22),(.8,0),(.18,.21),(0,1),(-.18,.21),(-.8,0),(-.18,-.22)]],fill=c)
# A sunlit coastal stage, with the character in front of the horizon.
y,x=np.mgrid[:H,:W].astype(np.float32)
def wash(a,b,u):return np.uint8(np.clip(np.array(a)+np.clip(u,0,1)[:,:,None]*(np.subtract(b,a)),0,255))
arr=wash((232,250,244),(127,214,214),y/1460)
light=np.exp(-((x-160)**2+(y-525)**2)/615000)
arr=arr.astype(float)+(255-arr)*light[:,:,None]*.63
for distance,width,amt in [(520,80,.21),(815,245,.28),(1010,36,.25),(1610,260,.19)]:
 beam=np.clip((width-abs(x+y*.57-distance))/13,0,1)
 arr+=(255-arr)*beam[:,:,None]*amt
bg=Image.fromarray(np.uint8(arr))
g=ImageDraw.Draw(bg,'RGBA')
g.ellipse((92,204,1060,1172),fill=(255,254,242,153))
g.arc((59,171,1093,1205),190,348,fill=(255,255,255,195),width=3)
g.ellipse((807,351,923,467),fill=(255,219,153,218))
def curve(base,amp,period,offset):
 return [(x,base+amp*math.sin(x/period+offset)) for x in range(-10,1100,4)]
def sea(line,color):
 g.polygon(line+[(1090,H),(-10,H)],fill=color)
sea(curve(1050,18,250,2),(91,191,198,140))
sea(curve(1112,14,170,4),(210,249,233,180))
sea(curve(1178,34,260,1),(255,254,243,224))
sea(curve(1270,30,220,-1),(255,255,255,123))
rng=np.random.default_rng(12)
for _ in range(90):
 xx=int(rng.uniform(0,W));yy=int(rng.uniform(1065,1190))
 g.rounded_rectangle((xx,yy,xx+int(rng.uniform(10,82)),yy+int(rng.uniform(2,6))),3,(255,255,255,int(rng.uniform(45,155))))
for sz in range(15,0,-1):
 g.ellipse((556-sz*19,1532-sz*2.8,556+sz*19,1532+sz*2.8),fill=(24,119,143,4))
g.ellipse((230,1484,882,1580),outline=(73,169,171,104),width=2)
g.ellipse((196,1476,916,1588),outline=(73,169,171,63),width=2)
# Title and signature
spaced(g,75,87,'NAGI SEO',roman,teal,7)
txt(g,66,174,'瀬尾 凪',jp,ink)
g.line((457,141,629,141),fill=(37,127,138,145),width=2)
star(g,643,141,13,sun)
spaced(g,708,108,'Live2D',num,teal,4)
txt(g,705,163,'3Dボーン v2',goth,ink)
base=np.asarray(bg).copy()
del arr,x,y,beam,light
starts=[0,105,198,287,398,504,567]
titles=[('手を振る','WAVE'),('手を差し出す','PRESENT'),('おじぎ','BOW'),('左右の重心移動','WEIGHT SHIFT'),('顔の左右往復','HEAD TURN'),('口の開閉','MOUTH MOVEMENT')]
strips=[]
for k,(title,en) in enumerate(titles):
 strip=Image.new('RGB',(W,332),ink)
 h=ImageDraw.Draw(strip)
 h.line((245,78,245,185),fill='#6ab8b9',width=2)
 txt(h,68,129,'%02d'%(k+1),serif,mint)
 txt(h,290,109,title,sans,'#fffdf3')
 spaced(h,294,184,en,cap,mint,3)
 for j in range(6):
    xx=76+146*j
    h.rounded_rectangle((xx,241,xx+132,246),3,fill='#89d3c6' if j<k else '#396171')
 strips.append(np.asarray(strip))
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def frame(i):
 k=np.searchsorted(starts,i,side='right')-1
 t=i/N*2*math.pi
 pic=Image.fromarray(base)
 h=ImageDraw.Draw(pic,'RGBA')
 for j,(xx,yy,size) in enumerate([(157,450,28),(190,407,10),(934,717,33),(887,781,14),(174,917,19),(714,323,13),(895,996,11),(126,805,12),(828,666,13)]):
    star(h,xx+7*math.sin(t+j),yy+12*math.cos(t*2+j),size*(.79+.21*math.sin(t*6+j)),(255,255,255,232) if j%3 else (255,187,97,236))
 for j in range(14):
    xx=85+(j*149)%930; yy=1081+(j*31)%93
    a=math.sin(3*t+j*7)
    h.line((xx+a*27,yy,xx+27+a*33,yy),fill=(255,255,250,230),width=4)
 pic=np.asarray(pic).copy()
 zoom=ease((i-386)/19)*(1-ease((i-548)/18))
 speak=ease((i-496)/13)*(1-ease((i-548)/18))
 scale=.694+.96*zoom+.27*speak
 ox=556-640*scale
 oy=237-102*scale+36*zoom
 layer=cv.warpAffine(raw[i],np.array([[scale,0,ox],[0,scale,oy]]),(W,1610),flags=cv.INTER_LINEAR)
 if not zoom:
    assert not (layer[:,:3,3].any() or layer[:,-3:,3].any() or layer[-2:,:,3].any()),i
 # Premultiplied source over background
 inv=cv.cvtColor(255-layer[:,:,3],cv.COLOR_GRAY2RGB)
 pic[:1610]=cv.add(cv.multiply(pic[:1610],inv,scale=1/255),layer[:,:,:3])
 if zoom>0:
    roi=pic[225:1300]
    cv.addWeighted(roi,1+.56*zoom,cv.GaussianBlur(roi,(9,9),1.9),-.56*zoom,0,dst=roi)
 for y0,am,offset,color in [(1560,17,-.6,'#7dd6c9'),(1581,22,.6,ink)]:
    line=np.array(curve(y0,am,200,offset+.22*math.sin(2*t))+[(1090,H),(-10,H)],np.int32)
    cv.fillPoly(pic,[line],tuple(bytes.fromhex(color[1:])),lineType=cv.LINE_AA)
 pic[1610:]=strips[k][0:H-1610]
 length=(i-starts[k]+1)/(starts[k+1]-starts[k])
 xx=76+k*146
 cv.line(pic,(xx,1854),(xx+round(132*length),1854),(255,198,116),6,cv.LINE_AA)
 return pic
if len(sys.argv)==2:
 for i in [0,54,75,130,240,353,433,531]:
    if i<available:Image.fromarray(cv.resize(frame(i),(405,720),interpolation=cv.INTER_AREA)).save(w/f'test{i}.png')
else:
 assert available==N
 ff=sys.argv[2]
 enc=sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-i',str(w/'score.wav'),'-c:v','libx264','-crf','15','-preset','fast','-threads','6','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=瀬尾凪｜Live2D 全身モーション 3Dボーンv2','-metadata','artist=こまいろ日和・校内くらし試作部',str(d/(name+'.mp4'))],stdin=sp.PIPE)
 for i in range(N):
    pic=frame(i)
    if i==60:Image.fromarray(pic).save(d/'cover.jpg',quality=95,subsampling=0)
    enc.stdin.write(pic.tobytes())
 enc.stdin.close()
 assert enc.wait()==0
