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
roots=[];coords=[]; q=[]; cuffs=[]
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
  # Cuff edge and anatomical wrist are distinct. Fit the exposed bridge of skin.
  bridge={11:5,14:18,17:8,57:3,60:7,63:7,66:5,69:4,72:3}
  frame=int(f)
  # Displacement from the original cuff observation in front coordinates.
  toward=np.array([tx,ty])-targetW
  targetW+=unit(toward)*bridge.get(frame,min(2,max(0,(norm(toward)-78)*.38)))
  if frame==75:targetW[1]-=1.7
  x,z=np.meshgrid(np.arange(50,135,.5),np.arange(-87,40,.5))
  y=shoulder[1]+np.sqrt(np.maximum(0,A*A-(x-shoulder[0])**2-(z-shoulder[2])**2))
  dd=(targetW[0]-x)**2+(targetW[1]-y)**2
  wz=z+np.sqrt(np.maximum(0,B*B-dd))
  # Smooth depth guide shared by both variants of a frame.
  guide=np.interp(frame,[0,3,6,8,11,14,17,20,23,25,27,30,34,54,57,60,63,66,69,72,75,78,81,84],
      [-25,-27,-33,-48,-66,-76,-77,-58,-43,-37,-40,-40,-38,-40,-53,-65,-71,-67,-55,-42,-30,-26,-25,-25])
  cost=(x-targetE[0])**2+(y-targetE[1])**2+.35*(z-guide)**2+280*np.maximum(0,np.sqrt(dd)-B)**2
  if frame>=75 or frame==3:cost+=.4*(wz+14)**2
  if frame==75:cost+=.8*(wz+15)**2+3*(z+25)**2+1.8*(np.sqrt(dd)-B+.45)**2
  if frame in bridge:cost+=.45*(wz-{11:18,14:20,17:32,57:70,60:53,63:44,66:38,69:30,72:15}[frame])**2
  idx=np.unravel_index(np.argmin(cost),x.shape)
  e=np.array([x[idx],y[idx],z[idx]])
  if frame in (14,63):
   # Fit the elbow on the forearm sphere. Choose the closest shoulder
   # on the upper-arm sphere. Solve the girdle from the locked clavicle.
   g=mix(pt(0,'girdle'),pt(1,'girdle'),a)
   radius=base[0]['nodes']['shoulder.R']['lengthCm']*S
   depth=20 if frame==14 else 42
   best=None
   for dx in np.arange(-2,2.01,.25):
    for dy in np.arange(-2,3.51,.25):
     xy=targetE+[dx,dy]
     candidate=np.r_[xy,depth-math.sqrt(B*B-norm(xy-targetW)**2)]
     s=candidate+A*unit(shoulder-candidate)
     score=dx**2+dy**2+.45*norm(s-shoulder)**2+.05*(candidate[2]-guide)**2
     if best is None or score<best[0]:best=(score,candidate,s)
   _,e,shoulder=best
   wz[idx]=depth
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
  # Extend a relaxed hand towards its axis, rotating each link; keep MCP spread.
  h=unit(p['middleTip']-w)
  gain=min(.80,max(0,(norm(np.array([tx,ty])-w[:2])-76)/6))
  if frame==14:gain=1.0
  if gain:
   old={k:v.copy() for k,v in p.items()}
   for k in list(p)[3:]:
    parent=base[0]['nodes'][k+'.R']['parent'][:-2]
    v=old[k]-old[parent]
    d=gain if k=='palm' else gain*(.93 if frame==14 and k.startswith('middle') else .48) if k.endswith(('PIP','DIP','Tip')) and not k.startswith('thumb') else 0
    p[k]=p[parent]+norm(v)*unit(mix(unit(v),h,d))
   m=unit(p['middleMCP']-p['palm'])
   rot=mat(np.cross(m,h),gain*math.degrees(math.acos(np.clip(m@h,-1,1))))
   for digit in fingers:
    start=digit+('CMC' if digit=='thumb' else 'MCP')
    shift=(rot-np.eye(3))@(p[start]-p['palm'])
    for k in list(p)[4:]:
     if k.startswith(digit):p[k]+=shift
  # Slightly flex distal joints during the lift and return.
  curl=np.interp(frame,[6,11,14,17,20,54,60,63,69,75],[0,10,5,15,0,0,13,9,6,0])
  for j,digit in enumerate(fingers[1:]):
   joint=p[digit+'PIP']
   for end in ('DIP','Tip'):
    k=digit+end;p[k]=joint+mat([0,0,1],curl*(.85+j*.13))@(p[k]-joint)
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
   correction=mat(axis,min(66,math.degrees(math.acos(np.clip(np.dot(unit(haxis),target),-1,1)))))
   for k in list(p):
    if k not in ['shoulder','elbow','wrist']:p[k]=w+correction@(p[k]-w)
 # Spread the free fingers slightly in depth around MCPs. Score both
 # oblique views and the side with a front displacement bound.
 if i not in (0,10,33):
  dirs=np.radians([90,45,-45,0])
  proj=np.stack([-np.cos(dirs),np.zeros(4),np.sin(dirs)],axis=1)
  def overlap(d):
   return np.maximum(0,7.5-np.hypot(proj@d,d[1]))**2
  for finger,near in [('index','middle'),('ring','middle'),('little','ring')]:
   origin=p[finger+'MCP']
   candidates=[]
   for rot in np.arange(-6,6.01,.5):
    R=mat([1,0,0],rot)
    vs={s:origin+R@(p[finger+s]-origin) for s in ('PIP','DIP','Tip')}
    delta=vs['Tip']-p[finger+'Tip']
    if norm(delta[:2])>1.5 or norm(delta)>3.25:continue
    score=.075*rot**2+norm(delta[:2])**2
    for sub,fac in [('Tip',1),('DIP',.45)]:
     d=vs[sub]-p[near+sub]
     score+=fac*sum(overlap(d))
     if finger=='ring':score+=fac*.65*sum(overlap(vs[sub]-p['little'+sub]))
    candidates.append((score,rot,vs))
   for s,v in min(candidates)[2].items():p[finger+s]=v
 # Solve both shoulder links for all views, preserving v2 shoulder anchors elsewhere.
 clav=pt(0,'clavicle');radius=base[0]['nodes']['shoulder.R']['lengthCm']*S
 length=base[0]['nodes']['girdle.R']['lengthCm']*S
 shoulder=p['shoulder'];dist=norm(shoulder-clav);axis=unit(shoulder-clav)
 offset=(length**2+dist**2-radius**2)/(2*dist)
 center=clav+axis*offset
 delta=mix(pt(0,'girdle'),pt(1,'girdle'),a)-center
 girdle=center+math.sqrt(length**2-offset**2)*unit(delta-axis*(axis@delta))
 assert abs(norm(girdle-clav)-length)<1e-5 and abs(norm(shoulder-girdle)-radius)<1e-5
 roots.append([id,f,*np.round(girdle,5)])
 w=p['wrist'];fore=w-p['elbow']
 gap=0 if i in (0,10,33) else np.clip((w[:2]-targetW)@fore[:2]/(fore[:2]@fore[:2]),0,.148 if int(f)==14 else .16)
 cuff=w-gap*fore
 if gap>0: cuff[:2]+=unit(targetW-cuff[:2])*min(7 if int(f)==14 else 5,norm(targetW-cuff[:2])*.75)
 cuffs.append([id,f,*np.round(cuff,5),round(norm(cuff[:2]-targetW),3),round(norm(w-cuff),3)])
 for k,v in p.items():
  if k!='shoulder':
   n=base[0]['nodes'][k+'.R'];parent=n['parent'][:-2]
   assert abs(norm(v-p[parent])/S-n['lengthCm'])<.0001
  coords.append([id,f,k,*np.round(v,5)])
 q.append([id,f,*np.round(p['elbow'],2),*np.round(p['wrist'],2),round(norm(p['elbow'][:2]-targetE),2),round(norm(p['wrist'][:2]-targetW),2),round(norm(p["middleTip"][:2]-[tx,ty]),2)])
for name,fields,rows in [('girdle','id frame right930 down930 forward930',roots),('cuff','id frame x y z cuffError exposed',cuffs),('arm','id frame joint right930 down930 forward930',coords),('fit','id frame ex ey ez wx wy wz elbowResidual wristResidual middleResidual',q)]:
 with (D/(name+'.csv')).open('w',encoding='utf8',newline='') as h:csv.writer(h,lineterminator='\n').writerows([fields.split()]+rows)
