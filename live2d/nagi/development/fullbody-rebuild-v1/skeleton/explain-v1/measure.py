from pathlib import Path
import json,csv,math,bpy,hashlib
import numpy as np
D=Path(__file__).resolve().parent
A=D/'../../artwork/explain-v3'
V=D/'../common-v6'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(name,rows):
 with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
src=json.loads((V/'skeleton.json').read_text(encoding='utf8'))
poses=src['poses'];N=poses[0]['nodes'];K=list(N);S=930/169
fixed=[{k:np.array(n['cm'])*S for k,n in pose['nodes'].items()} for pose in poses]
views=read(A/'views.csv');obs=read(A/'observations.csv')
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(1e-8,norm(v)[...,None])
def proj(v,a):
 t=math.radians(a);return np.stack([-v[...,0]*math.cos(t)+v[...,2]*math.sin(t),930-v[...,1]],axis=-1)
def im(v):
 p=A/v['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==v['hash']
 pic=bpy.data.images.load(str(p.resolve()),check_existing=False)
 w,h=pic.size;buf=np.empty(w*h*4,'f');pic.pixels.foreach_get(buf);bpy.data.images.remove(pic)
 y=np.clip(np.rint(float(v['top'])+np.arange(931)*float(v['scale'])).astype(int),0,h-1)
 x=np.clip(np.rint(float(v['cx'])+np.arange(-270,271)*float(v['scale'])).astype(int),0,w-1)
 val=buf.reshape(h,w,4)[::-1][y[:,None],x]
 return (val[:,:,:3]*val[:,:,3:]+1-val[:,:,3:]).clip(0,1)
arm={}
for file in ['arm','girdle']:
 for r in read(A/(file+'.csv')):
  arm.setdefault(r['id'],{})[r.get('joint','girdle')+'.R']=np.array([float(r['right930']),930-float(r['down930']),float(r['forward930'])])
def measure():
 # Match v6 patches at two sampling strides. Offsets are image landmarks, not X-ray centres.
 anchors={};out=[]
 for j in (0,1):
  for v in views[50*j:50*j+5]:
   a=int(v['angle']);pic=im(v)
   ref=next(w for w in poses[j]['views'] if w['angle']==a)
   anchors[j,a]=(pic,ref)
 def grid(x,y,step):
  l=np.arange(-15,16,step);return (np.rint(y+l[:,None]).astype(int),np.rint(x+270+l[None,:]).astype(int))
 shift=np.arange(-16,17,2)
 def track(pic,base,x,y,stride):
  yy,xx=grid(x,y,stride)
  if min(yy[:,0])<17 or max(yy[:,0])>913:return None
  patch=base[yy,xx]
  if patch.std()<.042:return None
  d=pic[yy[None,None]+shift[:,None,None,None],xx[None,None]+shift[None,:,None,None]]-patch
  cost=np.abs(d).mean((2,3,4))+.000085*(shift[:,None]**2+shift[None,:]**2)
  i,j=np.unravel_index(cost.argmin(),cost.shape)
  return np.array([shift[j],shift[i]]),cost[i,j]
 for i,v in enumerate(views):
  r=obs[i//5];f=int(r['frame']);a=int(v['angle']);id=v['id']
  assert id==r['id'] and f==int(v['motionFrame'])
  pic=im(v);j=int(11<=f<=69)
  if a==-90 and f!=25:j=0
  base,ref=anchors[j,a]
  for k,(x,y,typ,tol) in ref['obs'].items():
   uv=(np.array([x,y])-np.array([ref['cx'],ref['top']]))/ref['scale']
   if f in (0,25,84):
    out.append([id,f,a,k,*uv,typ,tol,'v6']);continue
   if k in arm[id]:continue
   matches=[track(pic,base,*uv,t) for t in (5,6)]
   if None in matches:continue
   (d,c),(e,b)=matches
   if max(c,b)>.17 or norm(d-e)>5:continue
   out.append([id,f,a,k,*(uv+(d+e)/2),typ,max(tol,4),'patch'])
  if f in (0,25,84):continue
  for k,label,tol in [('elbow.R','elbow',12),('wrist.R','wrist',6),('middleTip.R','middleTip',5)]:
   if v[label]=='遮蔽候補':continue
   uv=proj(arm[id][k],a)
   if not a:
    if label=='elbow':uv=[2*(float(r['elbowX'])-170),float(r['elbowY'])*2]
    if label=='middleTip':uv=[-float(r['middleRight930']),float(r['middleDown930'])]
    if label!='wrist':
     out.append([id,f,a,k,*uv,'読取',tol,'front']);continue
   # Search for an ink/skin support region. Never equate the cuff edge with the joint.
   x,y=np.rint(uv).astype(int);rad=10 if label=='middleTip' else 15
   patch=pic[y-rad:y+rad+1,x+270-rad:x+270+rad+1]
   red,green,blue=patch.transpose(2,0,1)
   mask=((blue>red+.025)&(red>.39)) if label=='elbow' else ((red>green+.068)&(red>blue+.09)&(red>.48))
   yy,xx=np.where(mask)
   if len(xx)<6:continue
   if label=='middleTip':
    dr=unit(uv-proj(arm[id]['middleDIP.R'],a))
    dot=(xx-rad)*dr[0]+(yy-rad)*dr[1]
    select=dot>=dot.max()-3
    pt=np.array([x+xx[select].mean()-rad,y+yy[select].mean()-rad])-dr*2
   else:pt=[x+xx.mean()-rad,y+yy.mean()-rad]
   out.append([id,f,a,k,*pt,'局所推定',tol,'region'])
 write('observed',[['id','frame','angle','joint','x','y','visibility','width','method']]+out)
 print('measurements',len(out))
if __name__=='__main__':measure()
