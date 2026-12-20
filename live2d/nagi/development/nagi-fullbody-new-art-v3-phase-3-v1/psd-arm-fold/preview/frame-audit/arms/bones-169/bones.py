from pathlib import Path

out=Path(__file__).resolve().parent
d=out.parent
__file__=str(d/'compare.py')
exec(Path(__file__).read_text(encoding='utf8').split('def write(')[0])
rows=list(csv.reader((d/'arms.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
frames=[r for r in rows if r[3]=='指定']
seq={}
for f,options in refs.items():
 for name,p in options:
  hits=[r for r in frames if int(r[0])==f and r[5]==name]
  assert len(hits)==6,(f,name,len(hits))
  seq[f,name]=p,hits
print(len(seq),len(frames),len(refs))
imgs=[norm(p,phase(130)) for l,p in refs[130]]
v=cv.VideoCapture(str(d.parents[2]/'preview/psd.mp4'))
v.set(cv.CAP_PROP_POS_FRAMES,130)
imgs.append(v.read()[1][80:,:640])
v.release()

art0=norm(idle,0)
mod0=cv.imread(str(d.parents[2]/'preview/rest.png'))
diff=np.abs(mod0.astype(int)-art0)
print('idle pixels',np.sum(diff.max(2)>0),diff.max(),diff.mean())
for im in [art0,mod0]:
 y,x=np.where(abs(im.astype(float)-im[0,0]).max(2)>30)
 print(x.min(),x.max(),y.min(),y.max())
def xy(g,k):
 return np.array([[g[side*3][k:k+2],g[side*3][k+2:k+4],g[side*3+1][k+2:k+4]] for side in range(2)],float)
g1,g2=[seq[130,label][1] for label,p in refs[130]]
P,Q,M=xy(g1,9),xy(g2,9),xy(g1,16)
# middle MCP and tip manually located at 640 x 1024
def extend(a,extra):return np.concatenate([a,np.array(extra)],axis=1)
P=extend(P,[[[184,365],[170,379]],[[441,551],[431,587]]])
Q=extend(Q,[[[178,367],[160,385]],[[444,552],[435,589]]])
M=extend(M,[[[182,365],[170,380]],[[445,562],[437,598]]])
A=(P+Q)/2

g0=[r for r in rows if r[0]=='0']
pose0=extend(xy(g0,9),[[[191,560],[198,598]],[[449,560],[442,598]]])
def detect(im):
 coords=[]
 for side in (0,1):
  u,v,h=measure(0,im,0,side,0)
  coords.append([u[0][:2],v[0][:2],h[0][:2]])
 return np.array(coords)
pose0[:,:3]=detect(art0)
model0=pose0.copy()
model0[:,:3]=detect(mod0)
assert np.allclose(model0,pose0,atol=.01,rtol=0)
lengths=np.array([156,136,55,45])
def project(a,rest):
 p=a.copy()
 for side in p:
  e,w=side[1:3]
  vec=e-w
  e[:]=w+vec*min(1,136/np.linalg.norm(vec))
 distance=np.linalg.norm(np.diff(p,axis=1),axis=2)
 assert np.all(distance<=lengths+1e-8)
 z=np.sqrt(np.maximum(0,lengths**2-distance**2))
 z[z<1e-4]=0
 z[:,0]*=[-1 if rest else 1,-1]
 b=np.dstack([p,np.column_stack([np.zeros(2),z.cumsum(axis=1)])])
 assert np.allclose(np.linalg.norm(np.diff(b,axis=1),axis=2),lengths)
 return b
names=['肩','肘','手首','中指付け根','中指先']
results=[['姿勢','本人側','関節','原画X','原画Y','ボーンX','ボーンY','ボーンZ','現行X','現行Y','ボーンと原画の差','現行とボーンの差','現行と原画の差']]
segments=[['姿勢','本人側','区間','骨長','正面投影長','奥行き差','面外角','原画投影長','現行投影長']]
norm2=np.linalg.norm
def audit(label,a,m,rest):
 b=project(a,rest)
 for i in range(2):
  for k,n in enumerate(names):
   p=b[i,k,:2]
   r=a[i,k]
   t=m[i,k]
   results.append([label,'右左'[i],n,*np.round([*r,*b[i,k],*t,norm2(p-r),norm2(t-p),norm2(t-r)],3)])
   if k:
    v=b[i,k]-b[i,k-1]
    segments.append([label,'右左'[i],names[k-1]+'〜'+n,*np.round([lengths[k-1],norm2(v[:2]),v[2],np.degrees(np.arcsin(np.clip(v[2]/lengths[k-1],-1,1))),norm2(r-a[i,k-1]),norm2(t-m[i,k-1])],3)])
 return b
idleB=audit('待機',pose0,model0,True)
expB=audit('説明2案平均',A,M,False)
audit('説明02',P,M,False)
audit('追加0833',Q,M,False)
for name,t in [('joints',results),('segments',segments)]:
 with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as fp:csv.writer(fp,lineterminator='\n').writerows(t)
print(idleB.round(1),expB.round(1))
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('meiryo.ttc',n)
ink='#162941';muted='#4e6478';teal='#008577';gold='#cb5408';purple='#7147b7';blue='#2464ae'
def start(h,title,sub):
 global page,pen
 page=Image.new('RGB',(1560,h),'#edf2f6')
 pen=ImageDraw.Draw(page)
 pen.rectangle((0,0,1560,110),fill=ink)
 txt(38,32,title,31,'white')
 txt(40,80,sub,19,'#c8dcea')
def txt(x,y,t,n=20,c=ink,anchor='lm'):
 pen.text((x,y),t,font=font(n),fill=c,anchor=anchor)
def path(a,c,w=4):
 pen.line([tuple(p) for p in a],fill=c,width=w)
def dot(p,c,r=7):
 x,y=p
 pen.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=2)
def chain(arr,colors,sz=6):
 for i,(p,q) in enumerate(zip(arr,arr[1:])):
  path([p,q],'white',sz+3)
  path([p,q],colors[i],sz)
 for i,p in enumerate(arr):dot(p,colors[max(0,i-1)],sz+1)
def savepic(stem):page.save(out/(stem+'.png'))
colors=[blue,teal,purple,purple]
for rest,B,stem,title in [(True,idleB,'idle','待機姿'),(False,expB,'explain','説明  0.833 秒')]:
 start(828,'瀬尾 凪    /    '+title+'      3Dボーン三面図     •     169 cm','各図は同じ縮尺の正投影    /    1目盛り 50 px    /    色線は本人の右腕、灰色は左腕    /    肩の奥行きは左右とも 0')
 for i,(heading,axes) in enumerate([('01    正面','画面右 →       下 ↓'),('02    真横（本人の右側から）','← 手前       下 ↓'),('03    真上','画面右 →       手前 ↓')]):
  x=24+510*i
  pen.rounded_rectangle((x,129,x+492,702),14,'white')
  txt(x+19,163,heading,23)
  txt(x+20,201,axes,18,muted)
  origin=np.array([x+[246,186 if rest else 363,246][i],[278,278,483 if rest else 330][i]])
  scale=.93
  for dim in [0,1]:
   for t in range(-10,11):
    c=origin[dim]+t*50*scale
    if dim==0 and x+12<c<x+480:path([(c,230),(c,678)],'#e6eef4',1)
    if dim and 230<c<678:path([(x+12,c),(x+480,c)],'#e6eef4',1)
  pos=(B-[320,266.3,0])@np.array([[[1,0],[0,1],[0,0]],[[0,0],[0,1],[-1,0]],[[1,0],[0,0],[0,1]]][i])*scale+origin
  path(pos[:,0],ink,5)
  chain(pos[1],['#8293aa']*4,5)
  chain(pos[0],colors,6)
  offsets=([ [(-29,0),(-30,0),(-39,0),(-53,0)], [(-28,0),(30,0),(40,0),(-50,0)],[(0,25),(17,-23),(-36,-20),(-50,4)]] if rest else [[(0,-21),(-12,-26),(-56,-14),(-16,32)],[(-27,0),(0,-23),(0,-23),(0,26)],[(-29,0),(-29,0),(-38,0),(55,0)]])[i]
  for k,label in enumerate(['肩','肘','手首','中指先']):
   pt=pos[0,[0,1,2,4][k]]
   dx,dy=offsets[k]
   txt(pt[0]+dx,pt[1]+dy,label,17,ink,'mm')
  if rest and i==1:txt(x+246,650,'左右の腕がほぼ重なる',17,muted,'mm')
  if not rest:
   for t in [1,2,3]:
    if i==1:txt(origin[0]-93*t,657,str(t*100),15,muted,'mm')
    if i==2:txt(x+452,origin[1]+93*t,str(t*100),15,muted,'mm')
 for k,(label,c) in enumerate([('上腕   156 px',blue),('前腕   136 px',teal),('手   55 + 45 px',purple),('左腕・左手','#8293aa')]):
  x=51+385*k
  path([(x,742),(x+44,742)],c,7);txt(x+56,742,label,20)
 txt(51,790,f'右肘 Z  {B[0,1,2]:+.1f} px      右手首 Z  {B[0,2,2]:+.1f} px      /      '+('肘を奥に置いた一例。前腕は画面と平行にした最小補正。' if rest else '右腕を手前に出す仮説。手は中指を代表線とした近似。'),19,muted)
 savepic(stem+'-views')
start(875,'待機姿    /    全身原画 v3 とフェーズ3 v1','左から原画、推定ボーン、現行モデル、右肘の拡大。橙の輪は袖から推定した肘、青は骨長に合わせた肘。')
for i,(title,im) in enumerate([('全身原画 v3',art0),('原画 ＋ ボーン',art0),('現行 Live2D ＋ ボーン',mod0)]):
 x=22+i*340
 txt(x+160,152,title,21,ink,'mm')
 page.paste(Image.fromarray(im[:,:,::-1]).crop((80,0,560,1024)).resize((321,685)),(x,182))
 if i:
  for side in range(2):chain((idleB[side,:,:2]-[80,0])*321/480+[x,182],colors if not side else ['#8293aa']*4,4)
txt(1290,152,'右肘の補正量    2.3 px',21,ink,'mm')
page.paste(Image.fromarray(art0[:,:,::-1]).crop((197,350,273,426)).resize((468,468)),(1055,182))
def ring(pt):
 u,v=pt
 pen.ellipse((u-8,v-8,u+8,v+8),outline='white',width=5)
 pen.ellipse((u-7,v-7,u+7,v+7),outline=gold,width=3)
def detail(p):return (p-[197,350])*468/76+[1055,182]
c=detail(idleB[0,1,:2])
for k,col in [(0,blue),(2,teal)]:
 v=detail(idleB[0,k,:2])-c
 path([c,c+v*0.23],col,6)
dot(c,blue,8)
ring(detail(pose0[0,1]))
for k,t in enumerate(['原画の前腕    右 138.3   /   左 138.1 px','指定した長さ    左右とも 136 px','肩と手首を固定し、肘を手首側に移動']):txt(1064,698+47*k,t,19)
savepic('idle-compare')
start(1142,'原画 2案と現行 Live2D    /    説明  0.833 秒     F130','上段は描画そのもの。下段は同じ推定ボーンを重ねた図。橙色の輪が各画像で読み取った位置です。')
for i,(im,pts,title) in enumerate(zip(imgs,[P,Q,M],['原画    説明02','追加原画    v156・0833','フェーズ3 v1    肘・袖口・両手調整版'])):
 x=25+510*i
 txt(x+245,148,title,21,ink,'mm')
 pic=Image.fromarray(im[:,:,::-1])
 page.paste(pic.crop((107,214,487,614)).resize((490,516)),(x,180))
 # use a closer crop for the arm, including fingertips
 page.paste(pic.crop((105,210,350,417)).resize((490,414)),(x,710))
 def trans(t):return (t-[105,210])*2+[x,710]
 chain(trans(A[0]),colors,5)
 for pt in trans(pts[0]):
  u,v=pt
  pen.ellipse((u-8,v-8,u+8,v+8),outline='white',width=5)
  pen.ellipse((u-7,v-7,u+7,v+7),outline=gold,width=3)
savepic('explain-compare')


for name in ['idle-views','explain-views','idle-compare','explain-compare']:
 assert cv.imread(str(out/(name+'.png'))).shape[1]==1560
