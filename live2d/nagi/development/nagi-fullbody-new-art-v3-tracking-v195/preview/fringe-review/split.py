from pathlib import Path
import sys,csv,json
out=Path(__file__).resolve().parent
sys.path[:0]=[str(out.parent/'hair-audit'),str(out.parent/'hair-recheck')]
from hair import frames,refs,keys,art,v,features,brackets,labels,bands,mask
import numpy as np,cv2 as cv
cv.setNumThreads(2)
def read(f):
 with (out.parent/f).open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def write(f,head,rows):
 with (out/f).open('w',encoding='utf-8-sig',newline='') as s:
  w=csv.writer(s,lineterminator='\n');w.writerow(head)
  for r in rows:w.writerow([x if isinstance(x,(str,int)) else round(float(x),3) if np.isfinite(x) else '' for x in r])
cent=np.array([[float(r[k]) for k in ['L8','a8','b8']] for r in read('hair-recheck/palette.csv')])
names=['長い中央','短い左外','短い左内','短い右']
colors=[(64,191,255),(245,173,82),(93,214,108),(206,115,253)]
cols=['先端X','先端Y','中腹X','幅Y240','幅Y251','傾きX','最暗%','地色%','中間%','光沢%','最暗境界%','中間境界%','光沢境界%','内部画素']
def trace(im,c,threshold=6):
 c=round(c);top=199;left=c-94
 patch=im[top:295,left:c+67].copy()
 b,g,r=patch.astype('int16').transpose(2,0,1)
 m=(g<150)&(r>g-22)&(b-r>threshold)&(b-g>9)&(r<147)
 lab=cv.cvtColor(cv.GaussianBlur(patch,(3,3),.7),cv.COLOR_BGR2LAB)
 cat=np.argmin(((lab[:,:,None,:]-cent)**2).sum(axis=-1),axis=-1)+1
 tag=np.zeros_like(m,'uint8');vals=[]
 for j,(offset,slope,last) in enumerate([(0,-.23,288),(-41,-.54,263),(-18,-.16,268),(19,-.24,273)]):
  run=[]
  for y in range(224,last+1):
   z=y-top
   aim=94+offset+slope*(y-247)
   if not j:aim=94-.17*(y-247)-max(0,y-261)*.48
   maxdist=[17,10,6,8][j]
   if run and y-run[-1][0]<=3:aim=.68*aim+.32*np.mean(run[-1][1:])
   cand=[]
   for l,h in bands(m[z],0,1):
    width=h-l+1
    if j and (width>16 or (y>249 and width>10) or (y>255 and width>7) or (y>260 and width>5)):continue
    if not j and (width>54 or (y<255 and width<10) or (y<264 and width<5)):continue
    if not j and y>=258 and run and (l>run[-1][2]+1 or h<run[-1][1]-1 or width>run[-1][2]-run[-1][1]+6):continue
    if j and tag[z,l:h+1].any():continue
    dist=abs((l+h)/2-aim)
    if dist<=maxdist:cand.append((dist,l,h))
   if not cand:
    if y>=253 and (not run or y-run[-1][0]>=3):break
    continue
   _,l,h=min(cand)
   run.append((y,l,h));tag[z,l:h+1]=j+1
  def sample(y,width=False):
   a=[h-l+1 if width else left+(l+h)/2 for t,l,h in run if abs(t-y)<=2]
   return np.median(a) if len(a)>=2 else np.nan
  if run and run[-1][0]>= (265 if not j else 244):
   ty=run[-1][0];tx=left+np.mean([(l+h)/2 for y,l,h in run if y>=ty-2])
  else:tx=ty=np.nan
  area=tag==j+1
  inner=cv.erode(area.astype('uint8'),np.ones((3,3),'uint8'))>0
  v1=cat[inner]
  part=[np.nan]*7
  if len(v1)>=12:
   part=[*(100*np.bincount(v1,minlength=5)[1:]/len(v1)),*[100*cv.morphologyEx((cat>k).astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),'uint8'))[inner].mean() for k in (1,2,3)]]
  vals.append([tx,ty,sample(240),sample(240,True),sample(251,True),sample(251)-sample(240),*part,len(v1)])
 return np.array(vals),tag
def run():
 raw=np.memmap(Path(sys.argv[1])/'compare/turn-v195.rgb','uint8','r',shape=(97,960,640,3))
 R={(n,j):trace(r['im'],art[n][j][0][11])[0] for n in keys for j,r in enumerate(refs[n])}
 D=[];U=[];allparts=[]
 for n,f in enumerate(frames):
  x=cv.resize(raw[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
  a=features(x,n)
  U.append(trace(x,a[0][11])[0]);D.append(trace(f,v[n][0][11])[0])
  allparts.append(a[0])
 D,U,P=map(np.array,[D,U,allparts])
 rows=[];pairs=[];stats=[];parts=[]
 for n in range(97):
  for i,part in enumerate(names):
   rows.append([n,n/30,part,'/'.join(map(str,brackets(n))),*D[n,i],*U[n,i],*(U[n,i]-U[n-1,i] if n else U[n,i]*np.nan),*(U[n+1,i]-U[n,i] if n<96 else U[n,i]*np.nan)])
   for k in brackets(n):
    for j,r in enumerate(refs[k]):
     z=R[k,j][i]
     pairs.append([n,n/30,k,r['label'],part,*z,*D[n,i],*U[n,i],*(U[n,i]-z)])
  for i,name in enumerate(labels):
   parts.append([n,n/30,name,P[n,i],v[n][0][i],P[n,i]-P[n-1,i] if n else np.nan,P[n+1,i]-P[n,i] if n<96 else np.nan,*[art[k][0][0][i] for k in [brackets(n)[0],brackets(n)[-1]]]])
 for i,part in enumerate(names):
  for j,col in enumerate(cols):
   a=np.array([R[n,0][i,j] for n in keys[:-1]]);b=U[keys[:-1],i,j];d=D[keys[:-1],i,j]
   z=np.isfinite(a+b+d)
   if not z.any():continue
   a,b,d=a[z],b[z],d[z];dd=np.diff(U[:,i,j])
   peak=np.nanargmax(abs(dd))+1 if np.any(np.isfinite(dd)) else 0
   stats.append([part,col,len(a),np.median(a),np.median(b),np.median(d),np.ptp(a),np.ptp(b),np.mean(abs(b-a)),np.array(keys[:-1])[z][np.argmax(abs(b-a))],(b-a)[np.argmax(abs(b-a))],peak,dd[peak-1]])
 assert len(rows)==388 and len(pairs)==668
 write('fringe.csv',['F','秒','前髪','原画F']+[t+k for t in ['動画','圧縮前','圧縮前の前コマ差','圧縮前の次への差'] for k in cols],rows)
 write('pairs.csv',['F','秒','原画F','原画','前髪']+[t+k for t in ['原画','動画','圧縮前','圧縮前と原画の差'] for k in cols],pairs)
 write('summary.csv',['前髪','測点','時刻数','原画中央値','圧縮前中央値','動画中央値','原画範囲幅','圧縮前範囲幅','圧縮前平均絶対差','原画差最大F','符号付き差','隣接差最大F','前コマ差'],stats)
 write('outline.csv',['F','秒','測点','圧縮前','動画','前から','次へ','直前または同時刻原画','直後または同時刻原画'],parts)
if __name__=='__main__':run()
