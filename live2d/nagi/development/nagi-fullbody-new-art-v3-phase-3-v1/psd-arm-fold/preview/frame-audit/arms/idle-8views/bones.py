from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,csv
out=Path(__file__).resolve().parent
front=out.parents[5]/'nagi-fullbody-new-art-v3/art/idle.png'
# Coordinates in source PNGs, near side only. Shoulder, sleeve bend, wrist, MCP, middle fingertip.
marks={
'front':[[248.5,266.1,234.5,390.1,201.8,524.5,191,560,198,598],[391.5,266.1,404,390.4,437.4,524.5,449,560,442,598]],
'front-right':[[407,410,399,603,368,808,358,872,375,932],None],
'right':[[470,410,470,600,477,803,481,867,486,927],None],
'back-right':[[557,416,565,607,603,806,617,870,607,930],None],
'back':[[613,410,634,603,674,806,687,866,684,927],[375,410,355,603,316,806,306,866,310,927]],
'back-left':[None,[429,403,412,594,367,798,355,863,364,925]],
'left':[None,[518,409,512,598,497,806,494,868,495,933]],
'front-left':[None,[572,414,590,606,609,811,616,873,601,934]]}
labels=['正面原画','右斜め前','右側面','右斜め後ろ','真後ろ','左斜め後ろ','左側面','左斜め前']
names=['肩','肘','手首','中指付け根','中指先']
sizes=np.array([156,136,55,45])
pics=[];obs=[[],[]];raw=[['file','side','joint','x','y','scale']]
for i,(key,sides) in enumerate(marks.items()):
 pic=Image.open(front if i==0 else out/(key+'.png')).convert('RGBA')
 yy,xx=np.where(np.asarray(pic)[:,:,3]>128)
 assert min(xx)>0 and max(xx)<pic.width-1 and min(yy)>0 and max(yy)<pic.height-1
 scale=931/(max(yy)-min(yy)+1)
 pics.append((pic,scale,min(yy),(max(xx)+min(xx))/2))
 t=np.pi*i/4
 proj=np.array([[np.cos(t),0],[0,1],[np.sin(t),0]])
 for side,coords in enumerate(sides):
  if coords is None:continue
  q=np.array(coords).reshape(-1,2)
  for n,p in zip(names,q):raw.append([key,'RL'[side],n,*p,round(scale,7)])
  v=q.astype(float)*scale
  v[:,0]-=v[0,0]
  v[:,1]+=51-min(yy)*scale
  obs[side].append((i,proj,v,np.sqrt(4 if i==0 else 1)))
def write(file,a):
 with (out/file).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(a)
write('marks.csv',raw)
def fit(side):
 views=obs[side]
 mat=np.vstack([pr.T*w for i,pr,q,w in views])
 y=np.vstack([q.T*w for i,pr,q,w in views])
 free=np.linalg.lstsq(mat,y,rcond=None)[0].T
 free[0,[0,2]]=0
 def points(p):
  v=p.reshape(-1,2)
  unit=np.column_stack((v[:,0],np.ones(4),v[:,1]))
  return np.vstack([[0,266.1,0],[0,266.1,0]+np.cumsum(unit*(sizes/np.linalg.norm(unit,axis=1))[:,None],axis=0)])
 def loss(p):
  a=points(p)
  bend=np.diff(np.diff(a,axis=0)/sizes[:,None],axis=0)
  return np.concatenate([((a@pr-q)*w).ravel() for i,pr,q,w in views]+[(bend*145).ravel()])
 dif=np.diff(free,axis=0)
 p=(dif[:,[0,2]]/dif[:,1:2]).ravel()
 p[1::2]=[-.1,.05,.1,.12]
 damp=.01
 for it in range(200):
  r=loss(p)
  jac=np.stack([(loss(p+b)-loss(p-b))/2e-6 for b in np.eye(8)*1e-6],axis=1)
  delta=np.linalg.solve(jac.T@jac+np.eye(8)*damp,jac.T@r)
  if np.linalg.norm(delta)<1e-8:break
  if np.linalg.norm(loss(p-delta))<np.linalg.norm(r):p-=delta;damp=max(.001,damp*.4)
  else:damp*=5
 final=points(p)
 assert np.allclose(np.linalg.norm(np.diff(final,axis=0),axis=1),sizes)
 return free,final
arr=np.array([fit(i) for i in range(2)])
print(arr.round(1))
table=[['side','type','joint','X','Y','Z','length']]
res=[['file','side','type','joint','dx','dy','distance']]
for side in range(2):
 for k,mode in enumerate(['fit','fixed']):
  a=arr[side,k]
  for idx,n in enumerate(names):
   table.append(['RL'[side],mode,n,*np.round(a[idx]+[marks['front'][side][0],0,0],3),round(np.linalg.norm(a[idx]-a[idx-1]),3) if idx else ''])
  for i,pr,q,w in obs[side]:
   for n,v in zip(names,a@pr-q):res.append([list(marks)[i],'RL'[side],mode,n,*np.round(v,3),round(np.linalg.norm(v),3)])
write('positions.csv',table);write('errors.csv',res)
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

for overlay in [False,True]:
 start(1360,'瀬尾 凪    /    待機姿勢      '+('8方向のボーン比較' if overlay else '全身原画 v3 と7方向の参考画'),('青緑は原画と参考画から推定した位置、橙は指定骨長、白丸は読み取り位置。正面・背面以外は手前の腕だけを表示。' if overlay else '正面は全身原画 v3。ほかの7枚は正面をもとに制作した参考画。左右は本人基準。'))
 for i,(pic,s,top,cx) in enumerate(pics):
  x=21+(i%4)*382;y=130+(i//4)*609
  pen.rounded_rectangle((x,y,x+371,y+597),12,'white')
  txt(x+185,y+30,labels[i],22,ink,'mm')
  sc=s*.55
  orig=np.array([x+185-cx*sc,y+64-top*sc])
  size=tuple(round(n*sc) for n in pic.size)
  thumb=pic.resize(size,Image.Resampling.LANCZOS)
  page.paste(thumb,tuple(orig.round().astype(int)),thumb)
  if overlay:
   for side in range(2):
    for j,pr,q,w in obs[side]:
     if j!=i:continue
     base=np.array([orig[0]+marks[list(marks)[i]][side][0]*sc,y+64-51*.55])
     for k,col in [(1,gold),(0,teal)]:
      vec=base+arr[side,k]@pr*.55
      path(vec,col,3)
      for p in vec:dot(p,col,5)
     for u,v in base+q*.55:pen.ellipse((u-3,v-3,u+3,v+3),outline='white',width=2)
 savepic('overlay' if overlay else 'turnaround')
start(810,'待機姿勢     /     上腕・前腕・手の3Dボーン','青緑  8方向からの推定      橙  指定骨長 156・136・100 px      灰  前回の正面のみの推定      ／      正投影・50 px 間隔')
old=np.array([[float(t[n]) for n in [5,6,7]] for t in list(csv.reader((out.parent/'bones-169/joints.csv').read_text(encoding='utf-8-sig').splitlines()))[1:11]]).reshape(2,5,3)
assert np.allclose(np.linalg.norm(np.diff(old,axis=1),axis=2),sizes,atol=.002)
for i,(head,axis,mat) in enumerate([('正面','画面右 →     下 ↓',[[1,0],[0,1],[0,0]]),('真横（右腕）','← 手前      下 ↓',[[0,0],[0,1],[-1,0]]),('真上','画面右 →      手前 ↓',[[1,0],[0,0],[0,1]])]):
 x=25+510*i
 pen.rounded_rectangle((x,134,x+490,710),15,'white')
 txt(x+25,168,head,24);txt(x+25,205,axis,18,muted)
 center=np.array([x+245,273 if i<2 else 500])
 for t in range(-4,9):
  u,v=center+t*55
  if x+12<u<x+477:path([(u,238),(u,689)],'#e2e9ef',1)
  if 238<v<685:path([(x+12,v),(x+474,v)],'#e2e9ef',1)
 for a,col in [(old,'#a2afbe'),(arr[:,1]+np.array([[[248.5,0,0]],[[391.5,0,0]]]),gold),(arr[:,0]+np.array([[[248.5,0,0]],[[391.5,0,0]]]),teal)]:
  pos=(a-[320,266.1,0])@np.array(mat)*1.1+center
  if i!=1:path(pos[:,0],ink,3)
  for pp in pos[:1 if i==1 else 2]:
   path(pp,col,4)
   for pt in pp:dot(pt,col,6)
 if i!=2:
  for idx,n in [(0,'肩'),(1,'肘'),(2,'手首'),(4,'中指先')]:
   pt=pos[0,idx]
   txt(pt[0]-58,pt[1],n,17,ink,'mm')
 else:
  txt(x+245,325,'背中側',18,muted,'mm');txt(x+245,632,'正面側',18,muted,'mm')
txt(43,758,'肩を基準にした右肘の奥行き       8方向推定   0.0 px      /      指定骨長   −64.9 px      /      前回   −90.4 px',21)
savepic('views')
for mode in ['fit','fixed']:
 e=np.array([t[-1] for t in res[1:] if t[2]==mode and t[3]!='肩'])
 print(mode,len(e),np.sqrt(np.mean(e**2)))
