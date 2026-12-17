from pathlib import Path
import sys,csv,json
import cv2 as cv,numpy as np
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'hair-audit'))
from hair import frames,keys,refs,art,v,V,T,labels,brackets,features
cv.setNumThreads(2);cv.setRNGSeed(193)

zones={'分け目':(225,96,411,154),'光沢左':(174,145,320,213),'光沢右':(320,145,468,213),'前髪':(222,210,420,261),'耳と頬左':(153,281,302,353),'耳と頬右':(337,281,492,353),'後髪左':(145,350,251,438),'後髪右':(394,350,497,438),'長い横髪左':(204,456,284,607),'長い横髪右':(370,456,449,607),'毛先左':(214,607,286,659),'毛先右':(365,607,429,659),'袖外左':(70,600,146,732),'袖外右':(494,600,570,732)}
slices=[np.s_[y:b,x:r] for x,y,r,b in zones.values()]
def valid(feat):
 m=feat[3].astype('uint8').copy()
 for k,run in enumerate(feat[1]):
  l,h=[(184,317),(332,461)][k];m[456:674,l:h]=0
  for x,width,y in run:
   start=round(x-(width-1)/2);m[y,start:start+int(width)]=1
 m[655:,152:490]=0;m[260:295,222:418]=0
 return cv.erode(m,np.ones((7,7),np.uint8))>0
def lab(im):return cv.cvtColor(cv.GaussianBlur(im,(3,3),.7),cv.COLOR_BGR2Lab)
samples=np.vstack([lab(refs[n][0]['im'])[valid(art[n][0])][::24] for n in keys[:-1]]).astype('float32')
samples=samples[(samples[:,0]<136)&(samples[:,0]>20)]
centers=cv.kmeans(samples,4,None,(3,60,.01),5,cv.KMEANS_PP_CENTERS)[2]
centers=centers[centers[:,0].argsort()]
colors=cv.cvtColor(centers.round().astype('uint8')[None],cv.COLOR_Lab2RGB)[0]
print(colors,flush=True)
def extract(im,feat,cut=False):
 mask=valid(feat);a=lab(im)[mask].astype('float32')
 cat=np.zeros(mask.shape,'uint8')
 cat[mask]=1+np.argmin(((a[:,None,:]-centers)**2).sum(axis=2),axis=1)
 lines=[]
 for k in range(1,4):
  m=cv.morphologyEx((cat>k).astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),'uint8'))
  lines.append((m>0)&cv.erode(mask.astype('uint8'),np.ones((3,3),'uint8')).astype(bool))
 data=[]
 for i,r in enumerate(slices):
  b=mask[r]
  if b.sum()<28 or (cut and i>=10):data.append([np.nan]*7);continue
  data.append([*np.bincount(cat[r][b],minlength=5)[1:5]*100/b.sum(),*[100*z[r].sum()/b.sum() for z in lines]])
 return cat,np.array(data),cv.cvtColor(im,cv.COLOR_BGR2GRAY)
def motion(before,after):
 flow=cv.calcOpticalFlowFarneback(after[2],before[2],None,.5,3,19,3,5,1.2,0)
 y,x=np.indices(after[0].shape,dtype='float32');mx=x+flow[:,:,0];my=y+flow[:,:,1]
 prev=cv.remap(before[0],mx,my,cv.INTER_NEAREST)
 now=after[0];m=(now>0)&(prev>0)
 diff=cv.absdiff(cv.remap(before[2],mx,my,cv.INTER_LINEAR),after[2])
 result=[]
 for r in slices:
  ok=m[r];z=flow[r][ok]
  if len(z)<28:result.append([np.nan]*8);continue
  u=now[r][ok];b=prev[r][ok]
  result.append([*np.median(-z,axis=0),np.percentile(np.linalg.norm(z,axis=1),90),diff[r][ok].mean(),np.mean(b!=u)*100,*[np.mean((b>k)!=(u>k))*100 for k in (1,2,3)]])
 return np.array(result)
def write(name,cols,data):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols)
  for row in data:w.writerow([z if isinstance(z,(str,int)) else round(float(z),3) if np.isfinite(z) else '' for z in row])
if __name__=='__main__':
 write('palette.csv',['色','RGB','L8','a8','b8'],[[k+1,'#%02x%02x%02x'%tuple(c),*centers[k]] for k,c in enumerate(colors)])
 ref={(n,j):extract(r['im'],art[n][j],'v85' in r['file'])[1] for n in keys for j,r in enumerate(refs[n])}
 raw=np.memmap(Path(sys.argv[1])/'compare/turn-v193.rgb','uint8','r',shape=(97,960,640,3))
 S=[];F=[];U=[];W=[];P=[]
 for n,im in enumerate(frames):
  x=cv.resize(raw[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
  feat=features(x,n);P.append(feat[0])
  current=extract(im,v[n]);uncompressed=extract(x,feat)
  S.append(current[1]);U.append(uncompressed[1])
  if n:
   F.append(motion(last,current));W.append(motion(old,uncompressed))
  else:
   F.append(np.full((14,8),np.nan));W.append(F[0])
  last=current;old=uncompressed
 S,F,U,W,P=map(np.array,[S,F,U,W,P])
 cols=['最暗%','地色%','中間色%','光沢%','最暗境界%','中間境界%','光沢境界%']
 names=['推定移動X','推定移動Y','移動90百分位','補正後明度差','色変化%','最暗境界通過%','中間境界通過%','光沢境界通過%']
 matches=[];steps=[];table=[]
 for n in range(97):
  options=[(m,j) for m in brackets(n) for j in range(len(refs[m]))]
  for i,part in enumerate(zones):
   for m,j in options:
    a=ref[m,j][i];matches.append([n,n/30,part,m,refs[m][j]['label'],*a,*S[n,i],*(S[n,i]-a)])
   steps.append([n,n/30,part,*S[n,i],*F[n,i],*(F[n+1,i] if n<96 else [np.nan]*8),*W[n,i]])
  def peak(k):
   if k==0 or k>96:return ['',np.nan,'',np.nan]
   a=np.nanargmax(F[k,:,3]);b=np.nanargmax(F[k,:,4])
   return [list(zones)[a],F[k,a,3],list(zones)[b],F[k,b,4]]
  table.append([n,n/30,'/'.join(map(str,brackets(n))),*peak(n),*peak(n+1)])
 assert len(matches)==167*14
 write('pairs.csv',['F','秒','部位','原画F','原画']+[t+c for t in ('原画','動画','差') for c in cols],matches)
 write('steps.csv',['F','秒','部位',*cols]+[t+c for t in ('前から','次へ','圧縮前で前から') for c in names],steps)
 write('frames.csv',['F','秒','原画F']+[t+c for t in ('前から','次へ') for c in ['明度差最大部位','明度差','色変化最大部位','色変化%']],table)
 write('raw.csv',['F','秒']+[t+c for t in ('圧縮前','動画','圧縮前の前コマ比','動画の前コマ比') for c in labels],[[n,n/30,*P[n],*V[n],*(P[n]-P[n-1] if n else P[n]*np.nan),*(V[n]-V[n-1] if n else V[n]*np.nan)] for n in range(97)])
 R=np.array([ref[n,0] for n in keys[:-1]])
 write('summary.csv',['部位','指標','時刻数','原画中央値','単体中央値','圧縮前中央値','原画対単体の平均絶対差'],[[part,c,np.isfinite(R[:,i,j]).sum(),np.nanmedian(R[:,i,j]),np.nanmedian(S[keys[:-1],i,j]),np.nanmedian(U[keys[:-1],i,j]),np.nanmean(abs(S[keys[:-1],i,j]-R[:,i,j]))] for i,part in enumerate(zones) for j,c in enumerate(cols)])
