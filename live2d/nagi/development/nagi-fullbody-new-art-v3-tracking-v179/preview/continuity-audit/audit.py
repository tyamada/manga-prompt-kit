from pathlib import Path
import re,csv,json,sys,cv2 as cv,numpy as np
from PIL import Image
out=Path(__file__).resolve().parent
dev=out.parents[2]
prefix='nagi-fullbody-new-art-v3'
if __name__=="__main__":raw=np.memmap(sys.argv[1],dtype='uint8',mode='r',shape=(567,960,640,3))
names=['wave','explain','bow','shift','turn','mouth']
jp=['手を振る','説明','お礼','左右の重心移動','顔の左右往復','口の開閉']
starts=[15,105,198,287,398,504]
ends=[96,189,278,389,494,566]
refs={}
for k,name in enumerate(names):
 folder=dev/(prefix+'-'+name+'-midpoints-v'+('3' if k==0 else '1'))
 for line in (folder/'README.md').read_text(encoding='utf8').splitlines():
  if not re.match(r'^\| \d+\.\d+ ',line):continue
  i=int(line.split('|')[3 if k==1 else 2])+[0,99,198,287,398,504][k]
  for label,file in re.findall(r'\[([^]]+)\]\((.*?png)\)',line):
   path=(folder/file).resolve()
   assert path.is_file()
   refs.setdefault(i,[]).append((label,path))
idle=refs[15][0][1]
def phase(i):
 return next((k for k in range(6) if starts[k]<=i<=ends[k]),-1)
def art(p,k):
 a=cv.imread(str(p),-1)
 if a.shape[2]==4:
  alpha=a[:,:,3:]/255.
  a=(a[:,:,:3]*alpha+244*(1-alpha)).astype('uint8')
 h,w=a.shape[:2]
 s=960/h if h!=1768 else 920/1723
 x=320-w*s/2;y=0
 if k==5 and w!=1145:
  s,x,y=(.5,193,41) if w==520 else (.58,33,7.5)
 elif k==4 and ('v85' in str(p) or 'v112' in str(p)):
  b,g,r=a.astype('int16').transpose(2,0,1)
  top=np.where(r<125)[0].min()
  ribbon=np.where((g-r>24)&(b>r))[0].mean()
  s=197/(ribbon-top);y=47-top*s;x=320-w*s/2
 elif w==1145:
  s=384/h;x=160
 elif k in [0,1]:
  yy=np.where(a.min(2)<212)[0]
  s=872/(np.ptp(yy)+1);x=320-w*s/2;y=48-yy.min()*s
 return cv.warpAffine(a,np.array([[s,0,x],[0,s,y]]),(640,960),borderValue=(244,244,244))
def measure(im,k):
 b,g,r=im.astype('int16').transpose(2,0,1)
 m=im.min(2)<212
 pos=[]
 skin=(r-g>15)&(r-b>22)&(r>155)
 if k==2:
  skin[:410]=False
 else:
  skin[:136]=False
  skin[:,247:393]=False
 skin[530:]=False
 _,lab,stats,centers=cv.connectedComponentsWithStats(skin.astype('uint8'))
 for side in (0,1):
  ids=[j for j,(x,y,w,h,area) in enumerate(stats) if j and (centers[j,0]>320)==side and area>110 and y<515]
  if ids:
   j=max(ids,key=lambda j:stats[j,4])
   y,x=np.where(lab[:stats[j,1]+40 if k in (2,3) else 530]==j)
   pos.extend([x.mean(),y.mean()])
  else:pos.extend([np.nan]*2)
 return m,np.array(pos)
def compare(im,m,pos,p,k):
 a,am,ap=cache[p,k]
 hand=[round(float(np.linalg.norm(pos[j:j+2]-ap[j:j+2])),1) for j in (0,2)]
 iou=round(100*np.sum(am&m)/np.sum(am|m),2)
 region='全身'
 roi=np.s_[48:550,50:580]
 if k==4:
  roi=np.s_[95:191,244:408];region='顔'
 if k==5:
  if 'blink' in p.name:roi=np.s_[131:150,127+160:199+160];region='目'
  elif 'midpoints' in str(p):roi=np.s_[131:181,287:359];region='目と口'
  else:roi=np.s_[163:181,311:335];region='口'
 if k>=4:hand=['',''];iou=''
 return [region,round(float(cv.absdiff(a[roi],im[roi]).mean()),2),iou,*hand]
def target(i):
 if i in refs:return '指定',[i]
 if phase(i)<0:return '待機',[-1]
 return '前後',[max(x for x in refs if x<i),min(x for x in refs if x>i)]
def write(name,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
cache={}
if __name__=="__main__":
 for i,items in refs.items():
  for label,p in items:
   k=phase(i)
   if (p,k) not in cache:
    a=art(p,k);cache[p,k]=(a,*measure(a,k))
 cache[idle,-1]=cache[idle,0]
 summary=[];details=[];images=[]
 cap=cv.VideoCapture(str(out.parent/'continuity-v179-ritsu.mp4'))
 assert cap.get(cv.CAP_PROP_FPS)==30
 for i in range(567):
  ok,frame=cap.read()
  assert ok and frame.shape==(960,1600,3)
  im=frame[:,:640].copy()
  k=phase(i)
  gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
  if not i:prev=gray
  diff=cv.absdiff(gray,prev)
  prev=gray
  m,pos=measure(im,k)
  label,ids=target(i)
  for j in ids:
   for name,p in refs[j] if j>=0 else [('待機',idle)]:
    path=p.relative_to(dev).as_posix()
    details.append([i,f'{i/30:.3f}',label,j if j>=0 else '',name,path,*compare(im,m,pos,p,k)])
  stage=jp[k] if k>=0 else '待機'
  change=[int((diff[s]>27).sum()) for s in [np.s_[:,:],np.s_[:220,240:410],np.s_[220:470,395:],np.s_[790:]]]
  exact=cv.absdiff(raw[i],raw[max(0,i-1)])
  summary.append([i,f'{i/30:.3f}',stage,label,*change,int(np.any(exact!=0,2).sum()),round(float(cv.Laplacian(gray[47:115,252:393],cv.CV_64F).var()),1),*np.round(pos,1)])
  images.append(im)
  if len(images)==21:
   sheet=np.vstack([np.hstack(images[j:j+7]) for j in range(0,21,7)])
   assert cv.imwrite(str(out/f'sheet-{i//21:02}.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,93])
   images=[]
 assert not cap.read()[0]
 write('frames.csv',[['F','秒','動作','比較','前コマ差画素','頭周辺','右肩周辺','足元','非圧縮変更画素','頭髪鮮鋭度','左手X','左手Y','右手X','右手Y']]+summary)
 write('compare.csv',[['F','秒','比較','原画F','名称','原画','対象','RGB平均絶対差','輪郭IoU%','左手距離px','右手距離px']]+details)
 print(len(summary),len(details),len(refs),len(set(d[5] for d in details)))
