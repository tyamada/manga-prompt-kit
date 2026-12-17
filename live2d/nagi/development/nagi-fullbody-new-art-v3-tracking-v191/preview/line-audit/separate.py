from pathlib import Path
import numpy as np,cv2 as cv,sys,csv
root=Path(__file__).resolve().parent
def measure(folder,v):
 seq=np.memmap(Path(folder)/f'compare/turn-v{v}.rgb','uint8','r',shape=(97,960,640,3))
 result=[]
 for n,frame in enumerate(seq):
  b=frame[128:146,254:378,1]
  num,lab,stats,centers=cv.connectedComponentsWithStats((b<104).astype('uint8'))
  blobs=[]
  for j,(x,y,w,h,size) in enumerate(stats[1:],1):
   if size>2 or y<1 or y+h>=17:continue
   ring=lab[max(y-2,0):y+h+2,max(x-2,0):x+w+2]
   if any(stats[k,-1]>=18 for k in np.unique(ring) if k>0):blobs.append((x+254,y+128))
  result.append(blobs)
 return result
a=measure(sys.argv[1],190);b=measure(sys.argv[2],191)
def classify(seq,folder):
 rows=list(csv.DictReader((folder/'frames.csv').open(encoding='utf-8-sig')))
 out=[]
 for i,pts in enumerate(seq):
  inner=outer=0
  for x,y in pts:
   if y>138:continue
   d=[min(abs((x-160)*2-float(row['動画'+side+'X'])) for row in rows[i*2:i*2+2]) for side in ['目頭','目尻']]
   if min(d)>8:continue
   if d[0]<d[1]:inner+=1
   else:outer+=1
  out.append([inner,outer])
 print(np.sum(out,axis=0))
 return out
pa=classify(a,root.parents[2]/'nagi-fullbody-new-art-v3-tracking-v190/preview/line-audit')
pb=classify(b,root)
with (root/'separate.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','秒','v190目頭','v190目尻','v191目頭','v191目尻','v190候補座標','v191候補座標'])
 for i in range(97):w.writerow([i,round(i/30,3),*pa[i],*pb[i],*[' '.join(f'{x},{y}' for x,y in pts) for pts in (a[i],b[i])]])
