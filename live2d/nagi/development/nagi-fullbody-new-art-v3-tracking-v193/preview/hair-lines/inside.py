from pathlib import Path
import sys
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'hair-audit'))
from hair import frames,refs,keys,v,art,V,A,T,brackets,mask,labels,yaw
import numpy as np,cv2 as cv,csv,json
cv.setNumThreads(2)
zones={'分け目':(225,96,411,154),'光沢左':(174,145,320,213),'光沢右':(320,145,468,213),'前髪':(222,210,420,261),'耳と頬左':(153,281,302,353),'耳と頬右':(337,281,492,353),'後髪左':(145,350,251,438),'後髪右':(394,350,497,438),'長い横髪左':(204,456,284,607),'長い横髪右':(370,456,449,607),'毛先左':(214,607,286,659),'毛先右':(365,607,429,659),'袖外左':(70,600,146,732),'袖外右':(494,600,570,732)}
def roi(r):
 x,y,u,b=r
 return np.s_[y:b,x:u]
def extract(im,feat,feat_angle,cut=False):
 m=feat[3].astype('uint8').copy()
 # Restrict chest samples to the tracked locks, excluding ribbon, buttons and skirt.
 for k,run in enumerate(feat[1]):
  l,h=[(184,317),(332,461)][k]
  m[456:674,l:h]=0
  for x,width,y in run:
   start=round(x-(width-1)/2)
   m[y,start:start+int(width)]=1
 m[655:,152:490]=0
 m[260:295,222:418]=0
 lum=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 z=cv.GaussianBlur(lum,(3,3),.7)
 inside=cv.erode(m,np.ones((7,7),np.uint8))>0
 dark=z<56;bright=z>=91
 def edge(t):
  return (cv.morphologyEx(t.astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0)&inside
 shade,light=edge(dark),edge(bright)
 fine=(cv.Canny(z,18,36,L2gradient=True)>0)&inside&~shade&~light
 cat=np.zeros_like(m);cat[inside]=1;cat[inside&dark]=2;cat[inside&bright]=3
 lines=np.zeros_like(m);lines[fine]=1;lines[shade]=2;lines[light]=3
 boundary=(cv.morphologyEx(m,cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0)
 lines[boundary]=4
 values=[]
 for i,zone in enumerate(zones.values()):
  y=roi(zone);valid=inside[y];c=cat[y][valid];s=lines[y][valid];g=lum[y][valid]
  if len(c)<28 or (i>=10 and cut):values.append([np.nan]*7);continue
  values.append([np.median(g),100*np.mean(c==2),100*np.mean(c==3),*[100*np.mean(s==j) for j in (2,3,1)],len(c)])
 hl=[]
 split=int(round(320+3.65*feat_angle))
 for j in (1,2):
  x,y,u,h=list(zones.values())[j]
  if j==1:u=split
  else:x=split
  b=cat[y:h,x:u]==3
  yy,xx=np.where(b)
  if len(xx)>35:
   hl.extend([xx.mean()+x,yy.mean()+y,len(xx),np.percentile(xx,95)-np.percentile(xx,5)])
  else:hl.extend([np.nan]*4)
 return lum,cat,lines,np.array(values),np.array(hl)
def temporal(im,prev):
 # Backward flow: sample the preceding image at the aligned location.
 flow=cv.calcOpticalFlowFarneback(im[0],prev[0],None,.5,3,19,3,5,1.2,0)
 yy,xx=np.indices(im[0].shape,dtype='float32')
 flow[:,:,0]+=xx;flow[:,:,1]+=yy
 def remap(a,mode=cv.INTER_LINEAR):return cv.remap(a,flow,None,mode)
 aligned=remap(prev[0])
 valid=(im[1]>0)&(remap(prev[1],cv.INTER_NEAREST)>0)
 err=cv.absdiff(im[0],aligned)
 flips=im[1]!=remap(prev[1],cv.INTER_NEAREST)
 vals=[]
 for zone in zones.values():
  t=roi(zone);k=valid[t]
  vals.append([np.mean(err[t][k]),100*np.mean(flips[t][k])] if k.sum()>28 else [np.nan]*2)
 return vals
def write(name,head,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head)
  for row in rows:w.writerow([x if isinstance(x,str) else round(float(x),3) if np.isfinite(x) else '' for x in row])
vid=[extract(im,v[n],yaw[n]) for n,im in enumerate(frames)]
source={n:[extract(r['im'],art[n][j],yaw[n],'v85' in r['file']) for j,r in enumerate(rs)] for n,rs in refs.items()}
D=np.array([r[3] for r in vid])
R=np.array([source[n][0][3] for n in keys])
H=np.array([r[4] for r in vid])
G=np.array([source[n][0][4] for n in keys])
flow=np.array([np.full((len(zones),2),np.nan)]+[temporal(vid[n],vid[n-1]) for n in range(1,97)])

def rawcheck():
 rows=[]
 for kind in ('turn','continuity'):
  path=Path(sys.argv[1])/f'compare/{kind}-v193.rgb'
  seq=np.memmap(path,'uint8','r',shape=(97 if kind=='turn' else 567,960,640,3))
  if kind=='continuity':seq=seq[398:495]
  opacity=np.loadtxt(out/(kind+'-opacity.csv'),delimiter=',',skiprows=1)
  for n,frame in enumerate(seq):
   im=cv.resize(frame[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
   g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
   vals=[]
   for side in [8,9]:
    t=roi(list(zones.values())[side]);m=vid[n][1][t]>0
    vals.extend([np.median(g[t][m]),D[n,side,0]])
   rows.append([kind,n,n/30,*opacity[n,1:5],*vals])
 write('fade.csv',['映像','F','秒','左横髪α','右横髪α','左服α','右服α','左圧縮前','左単体動画','右圧縮前','右単体動画'],rows)
def clean(x):return np.where(np.isfinite(x),np.round(x,2),None).tolist()
def save():
 names=['明度','暗部%','明部%','影境界%','光沢境界%','中間線%','対象面積']
 hl=[s+k for s in '左右' for k in ('光沢中心X','光沢中心Y','光沢面積','光沢横幅90%')]
 measures=[];pairs=[];stats=[];report=[];tiles=[]
 def add(im,f):
  # Coded contours, using only the boundaries inside each hair region.
  line=f[2]
  shown=(im.astype(float)*.50+np.array([20,13,10])).astype('uint8')
  for k,bgr in enumerate([(210,170,151),(180,242,47),(42,188,255),(201,185,255)],1):shown[line==k]=bgr
  tiles.append(np.hstack([t[80:736,64:576] for t in (im,shown)]))
  return len(tiles)-1
 ids={(n,j):add(r['im'],source[n][j]) for n in keys for j,r in enumerate(refs[n])}
 for n in range(97):
  opts=[]
  for j in brackets(n):
   for k,r in enumerate(refs[j]):
    z=source[j][k]
    opts.append([j,r['label'],ids[j,k],clean(z[3]),clean(z[4])])
    for i,title in enumerate(zones):
     pairs.append([n,n/30,j,r['label'],title,*z[3][i],*D[n,i],*(D[n,i]-z[3][i])])
  for i,title in enumerate(zones):
   measures.append([n,n/30,title,*D[n,i],*(D[n,i]-D[n-1,i] if n else [np.nan]*7),*flow[n,i],*(flow[n+1,i] if n<96 else [np.nan]*2)])
  report.append(dict(im=add(frames[n],vid[n]),a=opts,x=clean(D[n]),h=clean(H[n]),flow=clean(flow[n])))
 for i,title in enumerate(zones):
  for k,name in enumerate(names):
   a,b=R[:-1,i,k],D[keys[:-1],i,k]
   use=np.isfinite(a+b)
   if not use.any():continue
   stats.append([title,name,int(use.sum()),np.median(a[use]),np.median(b[use]),np.mean(abs(a[use]-b[use]))])
 write('summary.csv',['部位','指標','時刻数','原画中央値','動画中央値','平均絶対差'],stats)
 write('parts.csv',['F','秒','部位',*names,*['前コマ差'+k for k in names],'前コマ補正残差','前コマ色区分変化%','次コマ補正残差','次コマ色区分変化%'],measures)
 write('pairs.csv',['F','秒','原画F','原画','部位']+[x+k for x in ('原画','動画','差') for k in names],pairs)
 assert len(pairs)==167*len(zones)
 interp=np.array([np.interp(np.arange(97),keys,col) for col in G.T]).T
 write('highlights.csv',['F','秒','参照F']+[x+k for x in ['動画','原画または補間','差','前コマ変化'] for k in hl],[[n,n/30,'/'.join(map(str,brackets(n))),*H[n],*interp[n],*(H[n]-interp[n]),*(H[n]-H[n-1] if n else [np.nan]*8)] for n in range(97)])
 for i in range(0,len(tiles),12):
  block=tiles[i:i+12]
  while len(block)%3:block.append(np.zeros_like(block[0]))
  final=np.vstack([np.hstack(block[j:j+3]) for j in range(0,len(block),3)])
  assert cv.imwrite(str(out/f'view-{i//12}.webp'),final,[cv.IMWRITE_WEBP_QUALITY,94])
 data=json.dumps([list(zones),report],ensure_ascii=False,allow_nan=False,separators=(',',':'))
 (out/'index.html').write_text((out/'template.txt').read_text(encoding='utf8').replace('FRAME_DATA',data),encoding='utf8')
if __name__=='__main__':
 rawcheck()
 save()
