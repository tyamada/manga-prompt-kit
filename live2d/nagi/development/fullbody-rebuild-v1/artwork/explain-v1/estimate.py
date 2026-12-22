from pathlib import Path
import numpy as np, json, csv, math
D=Path(__file__).resolve().parent
base=json.loads((D/'../../skeleton/common-v6/skeleton.json').read_text(encoding='utf8'))['poses']
S=930/169
def pt(j,k):
 x,y,z=base[j]['nodes'][k+'.R']['cm']
 return np.array([x*S,930-y*S,z*S])
def norm(v):return np.linalg.norm(v)
def unit(v):return v/norm(v)
def mix(a,b,t):return (1-t)*a+t*b
def mat(axis,deg):
 x,y,z=unit(np.array(axis,dtype=float))
 c=np.cos(np.radians(deg));s=np.sin(np.radians(deg))
 u=np.array([x,y,z])
 return c*np.eye(3)+(1-c)*np.outer(u,u)+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
A,B=[base[0]['nodes'][k+'.R']['lengthCm']*S for k in ['elbow','wrist']]
fingers=['thumb','index','middle','ring','little']
spec=list(csv.reader((D/'observations.csv').open(encoding='utf-8-sig')))[1:]
coords=[]; q=[]
for i,(id,f,*d) in enumerate(spec):
 wx,wy,ex,ey,tilt,yaw,mouth,tx,ty=map(float,d)
 a=round(min(1,tilt/75),6)
 shoulder=mix(pt(0,'shoulder'),pt(1,'shoulder'),a)
 targetW=np.array([(170-wx)*2,wy*2])
 targetE=np.array([(170-ex)*2,ey*2])
 if i in (0,10,33):
  j=int(i==10)
  p={k:pt(j,k) for k in ['shoulder','elbow','wrist','palm']+[k+t for k in fingers for t in (['CMC','MCP','IP','Tip'] if k=='thumb' else ['MCP','PIP','DIP','Tip'])]}
 else:
  # Match the front projection; choose the bent elbow behind the shoulder, wrist forward.
  rawW=targetW.copy()
  # For excessively long projected hands allow at most 4 px at the wrist.
  toward=np.array([tx,ty])-targetW
  targetW+=unit(toward)*min(4,max(0,(norm(toward)-78)*.38))
  x,z=np.meshgrid(np.arange(50,135,.5),np.arange(-87,40,.5))
  y=shoulder[1]+np.sqrt(np.maximum(0,A*A-(x-shoulder[0])**2-(z-shoulder[2])**2))
  dd=(targetW[0]-x)**2+(targetW[1]-y)**2
  wz=z+np.sqrt(np.maximum(0,B*B-dd))
  cost=(x-targetE[0])**2+.7*(y-targetE[1])**2+.09*(z-mix(-25,-37,a))**2+.035*(wz-mix(-15,94,a))**2+200*np.maximum(0,np.sqrt(dd)-B)**2
  idx=np.unravel_index(np.argmin(cost),x.shape)
  e=np.array([x[idx],y[idx],z[idx]])
  w=e+B*unit(np.r_[targetW,wz[idx]]-e)
  p=dict(shoulder=shoulder,elbow=e,wrist=w)
  # Interpolate unit segment directions, retaining each phalanx length.
  u=min(1,max(0,(tilt-22)/36))
  R=mat([0,1,0],yaw)@mat([1,0,0],tilt-76)
  T=mat([1,0,0],tilt*.83)@mat([0,0,1],-min(18,tilt*.7))
  def add(k,parent):
   v0=pt(0,k)-pt(0,parent);v1=pt(1,k)-pt(1,parent)
   p[k]=p[parent]+unit(mix(T@v0,R@v1,u))*base[0]['nodes'][k+'.R']['lengthCm']*S
  add('palm','wrist')
  for k in fingers:
   parent='palm'
   for sub in (['CMC','MCP','IP','Tip'] if k=='thumb' else ['MCP','PIP','DIP','Tip']):
    add(k+sub,parent);parent=k+sub
  targetW=rawW
  handaxis=p['middleTip']-w
  twist=-max(0,yaw-12)*1.12
  if tilt<40:twist=0
  for k in list(p):
   if k not in ['shoulder','elbow','wrist']:p[k]=w+mat(handaxis,twist)@(p[k]-w)
  Dxy=np.array([tx,ty])-w[:2]
  haxis=p['middleTip']-w
  target=unit(np.r_[Dxy,math.sqrt(max(0,norm(haxis)**2-norm(Dxy)**2))])
  axis=np.cross(unit(haxis),target)
  if norm(axis)>1e-5:
   correction=mat(axis,min(22,math.degrees(math.acos(np.clip(np.dot(unit(haxis),target),-1,1)))*.82))
   for k in list(p):
    if k not in ['shoulder','elbow','wrist']:p[k]=w+correction@(p[k]-w)
 for k,v in p.items():
  if k!='shoulder':
   n=base[0]['nodes'][k+'.R'];parent=n['parent'][:-2]
   assert abs(norm(v-p[parent])/S-n['lengthCm'])<.0001
  coords.append([id,f,k,*np.round(v,5)])
 q.append([id,f,*np.round(p['elbow'],2),*np.round(p['wrist'],2),round(norm(p['elbow'][:2]-targetE),2),round(norm(p['wrist'][:2]-targetW),2),round(norm(p["middleTip"][:2]-[tx,ty]),2)])
for name,fields,rows in [('arm','id frame joint right930 down930 forward930',coords),('fit','id frame ex ey ez wx wy wz elbowResidual wristResidual middleResidual',q)]:
 with (D/(name+'.csv')).open('w',encoding='utf8',newline='') as h:csv.writer(h,lineterminator='\n').writerows([fields.split()]+rows)
