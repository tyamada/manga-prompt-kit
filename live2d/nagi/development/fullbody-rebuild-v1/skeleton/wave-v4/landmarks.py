from measure import image,np
import math
def locate(path,r,ang):
 rgb=image(path.resolve());h,w=rgb.shape[:2]
 R,G,B=rgb.transpose(2,0,1);mask=G<.63
 ys,xs=np.where(mask)
 t,b=int(ys.min()),int(ys.max())
 sc=(b-t)/930
 if min(t,h-1-b,xs.min(),w-1-xs.max())<1:print('border',path.name)
 ankles=np.where(mask[round(b-70*sc)])[0]
 cx=(float(ankles[0])+float(ankles[-1]))/2+21.668*math.sin(math.radians(ang))*sc
 pts={}
 # Outer calf midline in profile / separate knee silhouette in diagonal.
 line=np.where(mask[round(t+620*sc)])[0]
 if len(line):
  if abs(ang)==90:
   pts['knee.R' if ang>0 else 'knee.L']=[((line[0]+line[-1])/2-cx)/sc,620]
  else:
   gaps=np.where(np.diff(line)>8*sc)[0]
   if len(gaps):
    l=gaps[np.argmax(np.diff(line)[gaps])]
    for name,seg in zip(['knee.R','knee.L'],[line[:l+1],line[l+1:]]):
     if len(seg)>10*sc:pts[name]=[((seg[0]+seg[-1])/2-cx)/sc,620]
 for k,x,y in [('wrist.R','wx','wy'),('elbow.R','ex','ey'),('middleTip.R','mx','my')]:
  if not r[x]:continue
  u=float(r[x])*int(r['sheetWidth'])/600-int(r['x'])
  v=float(r[y])*int(r['sheetHeight'])/400
  assert 0<u<w and 0<v<h
  pts[k]=[(u-cx)/sc,(v-t)/sc]
 return cx,t,sc,pts
