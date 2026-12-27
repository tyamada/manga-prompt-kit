from pathlib import Path
import csv,math,bpy,numpy as np,json,hashlib
D=Path(__file__).resolve().parent
A=D/'../../artwork/wave-v1'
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

if __name__=='__main__':
 rows=[['id','frame','cx','floor','scale','top','waist']]
 for r in read(A/'front.csv'):
  path=(A/r['path']).resolve();assert hashlib.sha256(path.read_bytes()).hexdigest()==r['hash']
  im=image(path);h,w,_=im.shape;red,green,blue=im.transpose(2,0,1)
  ink=(red<.45)&(green<.43)&(blue<.59);y,x=np.where(ink);t=y.min();b=y.max()
  xx=x[y>b-32];cx=(xx.min()+xx.max())/2
  s=(b-t)/930
  waist=np.where(ink[:,int(cx-30*s):int(cx+30*s)].sum(1)>40*s)[0]
  waist=waist[waist>t+305*s][0]
  rows.append([r['id'],r['frame'],cx,b,s,0,round((waist-t)/s,2)])
 write(A/'measurements.csv',rows)
