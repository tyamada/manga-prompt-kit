from pathlib import Path
import hashlib, collections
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
def save(name,tab):
 with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f,lineterminator='\n').writerows(tab)
seen=set()
data=[]
log=[['F','motion','art','sha256','range','use','shoulder_span','upper_R','upper_L','fore_R','fore_L','hand_R','hand_L']]
for (f,name),(p,g) in sorted(seq.items()):
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 full=g[0][8]=='全身'
 keep=full and h not in seen
 vals=[round(np.hypot(float(g[3][9])-float(g[0][9]),float(g[3][10])-float(g[0][10])),2) if g[0][9] and g[3][9] else '']+[r[14] for r in [g[0],g[3],g[1],g[4],g[2],g[5]]]
 if keep:
  seen.add(h)
  data.append([f,*map(float,vals)])
 log.append([f,g[1][1],name,h,g[0][8],int(keep),*vals])
save('samples',log)
a=np.array(data)
print(len(data),collections.Counter((r[1],r[4],r[5]) for r in log[1:]))
sets=[a[:,1],a[:,2:4].ravel(),a[:,4:6].ravel(),a[:,6:].ravel()]
for x in sets:print(np.percentile(x,[50,75,90,95,97.5,99,100]).round(2))
# Compare the saved landmark measurements with fresh measurements of the actual art.
for (f,name),(p,g) in seq.items():
 if g[0][8]!='全身':continue
 im=norm(p,phase(f))
 for side in [0,1]:
  for i,m in enumerate(measure(f,im,0,side,0)):
   assert np.max(abs(m[0][:4]-np.array(g[3*side+i][9:13],float)))<.051,(f,name,side,i)
L=np.array([np.percentile(x,95) for x in sets])
stats=[['segment','n','p50','p90','p95','p99','max','over_p95','omit_motion_low','omit_motion_high']]
for i,x in enumerate(sets):
 omit=[]
 for motion in set(r[1] for r in log[1:]):
  sub=a[[r[1]!=motion for r in log[1:] if r[5]]]
  omit.append(np.percentile(sub[:,1] if i==0 else sub[:,2*i:2*i+2],95))
 stats.append([['span','upper','fore','wrist_to_skin_proxy'][i],len(x),*np.percentile(x,[50,90,95,99,100]).round(2),sum(x>L[i]),round(min(omit),2),round(max(omit),2)])
save('sizes',stats)
print(stats)
# Wrist, middle MCP, middle fingertip: open hands F59 and F62.
openhand=np.array([[[202,274],[190,229],[178,192]],[[205,276],[201,226],[197,185]]])
palm,digit=np.linalg.norm(np.diff(openhand,axis=1),axis=2).mean(0)
print(palm,digit)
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
lengths=np.array([L[1],L[2],palm,digit])
def lift(a):
 dist=np.linalg.norm(np.diff(a,axis=1),axis=2)
 dz=np.sqrt(np.maximum(0,lengths**2-dist**2))*[[1,1,1,1],[-1,1,1,1]]
 return np.dstack([a,np.column_stack([np.zeros(2),dz.cumsum(1)])])
B=lift(A)
print(B.round(1))
assert np.allclose(np.linalg.norm(np.diff(B,axis=1),axis=2),lengths)
tab=[['side','joint','art1_x','art1_y','art2_x','art2_y','X','Y','Z','model_x','model_y','model_minus_x','model_minus_y','offset','z_art1','z_art2']]
for i in range(2):
 for k,joint in enumerate(['肩','肘','手首','中指付け根','中指先']):
  delta=M[i,k]-A[i,k]
  tab.append(['右左'[i],joint,*np.round([*P[i,k],*Q[i,k],*B[i,k],*M[i,k],*delta,np.linalg.norm(delta),lift(P)[i,k,2],lift(Q)[i,k,2]],2)])
save('joints',tab)
print(np.linalg.norm(A-M,axis=2).round(2))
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
start(822,'瀬尾 凪    /    説明  0.833 秒      推定した腕と手の3Dボーン','同じ縮尺の正投影     •     1目盛り 50 px     •     本人の右腕を手前に差し出す仮説     •     指は中指の付け根と先端を結んだ参考線')
colors=[blue,teal,purple,purple]
for i,(title,axes) in enumerate([('01    正面','画面右 →       下 ↓'),('02    真横（本人の右側から）','← 手前       下 ↓'),('03    真上','画面右 →       手前 ↓')]):
 x=24+510*i
 pen.rounded_rectangle((x,129,x+492,702),14,'white')
 txt(x+19,163,title,23)
 txt(x+20,201,axes,18,muted)
 origin=np.array([x+[246,396,246][i],[251,251,311][i]])
 scale=1.12
 for dim in [0,1]:
  for t in range(-8,9):
   c=origin[dim]+t*50*scale
   if dim==0 and x+12<c<x+480:path([(c,230),(c,678)],'#e6eef4',1)
   if dim and 230<c<678:path([(x+12,c),(x+480,c)],'#e6eef4',1)
 pos=(B-[320,266.3,0])@np.array([[[1,0],[0,1],[0,0]],[[0,0],[0,1],[-1,0]],[[1,0],[0,0],[0,1]]][i])*scale+origin
 path(pos[:,0],ink,5)
 chain(pos[1],['#8293aa']*4,5)
 chain(pos[0],colors,7)
 for k,label in enumerate(['肩','肘','手首','中指先']):
  pt=pos[0,[0,1,2,4][k]]
  dx,dy=[[(0,-16),(-14,-24),(-56,-19),(-5,26)],[(-25,0),(0,-23),(0,-23),(0,26)],[(-30,0),(-29,0),(-37,0),(55,0)]][i][k]
  txt(pt[0]+dx,pt[1]+dy,label,17,ink,'mm')
 for t in range(3):
  if i==1:txt(origin[0]-112*(t+1),659,str((t+1)*100),15,muted,'mm')
  if i==2:txt(x+450,origin[1]+112*(t+1),str((t+1)*100),15,muted,'mm')
for k,(label,c) in enumerate([('右上腕   132.6 px',blue),('右前腕   138.5 px',teal),('右手・中指（仮）',purple),('左腕・左手（仮）','#8293aa')]):
 x=51+385*k
 path([(x,742),(x+44,742)],c,7);txt(x+56,742,label,20)
txt(51,788,'肩の奥行きを 0 とした推定値     /     右肘  +97.5 px      右手首  +232.6 px      奥行きの向きは原画だけでは確定できません。',19,muted)
savepic('views')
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
savepic('comparison')

for points in (A,M):
 delta=np.diff(points[0],axis=0)
 print('length, screen angle, tilt',np.round(np.column_stack([np.linalg.norm(delta,axis=1),np.degrees(np.arctan2(delta[:,1],delta[:,0])),np.degrees(np.arccos(np.minimum(1,np.linalg.norm(delta,axis=1)/lengths)))]),2))
assert len(seen)==153 and len(seq)==229 and len(refs)==202
assert np.allclose(B[:,:,:2],A)
assert cv.imread(str(out/'views.png')).shape==(822,1560,3)
assert cv.imread(str(out/'comparison.png')).shape==(1142,1560,3)
