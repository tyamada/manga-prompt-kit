from pathlib import Path
import csv,math,bpy,numpy as np,json,hashlib
D=Path(__file__).resolve().parent
A=D/'../../artwork/shift-v1'
V=D/'../common-v6'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as h:csv.writer(h,lineterminator='\n').writerows(rows)
v6=json.loads((V/'skeleton.json').read_text(encoding='utf8'))['poses'][0]
N=v6['nodes'];K=list(N);S=930/169;rest={k:np.array(r['cm'])*S for k,r in N.items()}
def image(path):
 im=bpy.data.images.load(str(path),check_existing=False);w,h=im.size;buf=np.empty(w*h*4,'f')
 im.pixels.foreach_get(buf);bpy.data.images.remove(im)
 rgb=buf.reshape(h,w,4)[::-1]
 return rgb[:,:,:3]*rgb[:,:,3:]+1-rgb[:,:,3:]
def scan():
 rows=[['id','frame','cx','floor','scale','top','sock','wristR','wristL','handY','tip','waist','waistX','headX','kneeX','w','h']]
 for r in read(A/'front.csv'):
  path=(A/r['path']).resolve();assert hashlib.sha256(path.read_bytes()).hexdigest()==r['hash']
  im=image(path);h,w,_=im.shape;red,green,blue=im.transpose(2,0,1)
  ink=(red<.45)&(green<.43)&(blue<.59);y,x=np.where(ink);t=y.min();b=y.max()
  xx=x[y>b-32];cx=(xx.min()+xx.max())/2
  dark=ink[:,int(cx-w*.09):int(cx+w*.09)].sum(1)
  sock=np.where((dark>w*.07)&(np.arange(h)>b-(b-t)*.31))[0][0]
  s=(b-sock)/240
  s={640:1,1024:1.5,889:1.79,992:1.55}[w]
  y,x=np.where((red>green+.064)&(red>blue+.1)&(red>.5)&(np.arange(h)[:,None]>b-s*510)&(np.arange(h)[:,None]<b-s*406))
  xx=(x-cx)/s;yy=930+(y-b)/s
  def hand(sign):
   mask=xx*sign>12
   ys=yy[mask];xs=xx[mask]*sign
   if len(xs)<8:return [0,0,0]
   ymin=np.percentile(ys,2)
   return [np.median(xs[ys<ymin+16]),ymin,np.percentile(ys[ys<min(523,ymin+86)],98)]
  a,d=hand(-1),hand(1)
  waist=np.where((dark>w*.075)&(np.arange(h)>b-623*s))[0][0]
  def center(y):
   row=int(b+(y-930)*s)
   z=np.where(ink[row])[0]
   if y==390:
    z=np.where((red[row]<.5)&(blue[row]<.65))[0]
    z=z[abs(z-cx)<79*s]
   return ((z.min()+z.max())/2-cx)/s
  def knees():
   row=int(b-303*s)
   z=np.where((red[row]>.5)&(red[row]>blue[row]+.06))[0]
   return ((z.min()+z.max())/2-cx)/s if len(z) else 0
  rows.append([r['id'],r['frame'],cx,b,*np.round([s,930+(t-b)/s,930+(sock-b)/s,a[0],d[0],(a[1]+d[1])/2,(a[2]+d[2])/2,930+(waist-b)/s,center(390),center(82),knees()],3),w,h])
 write(A/'measurements.csv',rows)
if __name__=='__main__':scan()
