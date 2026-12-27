import csv,sys,json,math,hashlib
from pathlib import Path
from math import sin,cos,pi,atan2,dist
def read(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,w):return tuple(x*w for x in a)
def unit(a):return mul(a,1/math.hypot(*a))
def cross(a,b):return tuple(a[i-2]*b[i-1]-b[i-2]*a[i-1] for i in range(3))
def basis(p):
 x=unit(sub(p['ear.R'],p['ear.L']))
 y=unit(cross(sub(p['nose'],p['head']),x))
 return x,y,cross(x,y)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def move(v,B):return tuple(dot(v,row) for row in B)
def angle(v):return atan2(-v[1],-v[0])
S=Path('../../skeleton')
rest={k:v['cm'] for k,v in json.loads((S/'common-v6/skeleton.json').read_bytes())['poses'][0]['nodes'].items()}
B=basis(rest)
frames=[rest]*567
bounds={}
for l in read('../../rigs/v1/inputs.csv'):
 raw=(S/l['motion']/'motion.json').read_bytes()
 assert hashlib.sha256(raw).hexdigest()==l['sha256']
 d=json.loads(raw)
 for i in range(d['frames']):
  t=int(l['start'])+i
  frames[t]={k:v[i] for k,v in d['positions'].items()}
  bounds[t]=min(i,d['frames']-1-i,5)/5
rot=[tuple(zip(*basis(p))) for p in frames]
mask=Path(sys.argv[1]).read_bytes()
parts={r['name']:r for r in read('../../artwork/parts-v2/manifest.csv')}
out=csv.writer(open('bones.csv','w',newline=''),lineterminator='\n')
out.writerow('mesh frame rx ry rz mx my mz tx ty tz upperDeg lowerDeg'.split())
guide=csv.writer(open('anchors.csv','w',newline=''),lineterminator='\n')
guide.writerow('mesh group node x_cm y_cm z_cm mask_support'.split())
from statistics import median
from functools import lru_cache
evidence=csv.writer(open('depth.csv','w',newline=''),lineterminator='\n')
evidence.writerow('mesh node y sourceY frontX sideDepth diagonalDepth rearDiagonalDepth oldZ newZ method front right45 right90 right135 back left135 left90 left45'.split())
prev={(a['mesh'],int(a['node'])):float(a['z_cm']) for a in read('../v1-turn-r37/anchors.csv')}
@lru_cache(None)
def strand(j,y,sign):
 # Mirror the image coordinate only for ranking samples from the ear toward the face.
 center=320-sign*45*cos(j*pi/4)+9*sin(j*pi/4)
 return sorted((x for x in range(round(center)-24,round(center)+25) if mask[(j*1024+y)*640+x]>100),reverse=sign<0)
def estimate(name,node,v,u):
 sign=1 if name.endswith('_R') else -1
 views=[1,2,3] if sign==1 else [7,6,5]
 quantile=.23 if 'Ear' in name else .72 if 'Side' in name else .46
 depth=[]
 anchor=max(126,v)
 for j in views:
  values=[]
  for y0 in range(anchor-2,anchor+3):
   row=strand(j,y0,sign)
   if row:
    px=row[round((len(row)-1)*quantile)]
    values.append((px-320-(u-320)*cos(j*pi/4))/sin(j*pi/4)*169/930)
  depth.append(median(values) if values else None)
 profile=depth[1]
 assert profile is not None
 # Profiles are less sensitive to lateral registration than obliques.
 oblique=[max(-1.5,min(1.5,z-profile)) for z in (depth[0],depth[2]) if z is not None]
 z=profile+.22*sum(oblique)
 if v<126:
  # Extrapolate the covered part towards the crown, with easing.
  z+=(rest['head'][2]-z)*min(.72,(126-v)/55)
 if 'ShortRoot' in name:
  # Fit a tangent to the first visible rows in each of the three near-side views.
  slopes=[]
  for j in views:
   pairs=[]
   for y0 in range(123,139):
    row=strand(j,y0,sign)
    if row:pairs.append((y0,row[round((len(row)-1)*quantile)]))
   slopes.append(median((b-a)/(l-k)/sin(j*pi/4)*169/930 for k,a in pairs for l,b in pairs if l-k>=6))
  # Hermite curve from head depth to the first visible cross section.
  end=profile+.22*sum(oblique)
  slope=max(-.04,min(.09,median(slopes)))
  s=(v-71)/55
  z=rest['head'][2]+(end-rest['head'][2])*s*s*(3-2*s)+55*s*s*(s-1)*slope
 if pts:z=.82*z+.18*pts[-1][2]
 states=[]
 for j in range(8):
  col=round(320+(u-320)*cos(j*pi/4)+z*930/169*sin(j*pi/4))
  states.append(next((label for g,label in [(0,'side'),(1,'bangs'),(2,'back')] if mask[((g*8+j)*1024+v)*640+col]>100),'none'))
 evidence.writerow([name,node,v,anchor,u,profile,depth[0],depth[2],prev[name,node],z,'inferred' if v<126 else 'visible-band',*states])
 return z

err=0
for r in read('../v1-turn-r33/pivots.csv'):
 name=r['mesh'];a=parts[name];x,y,w,h=[int(a[k]) for k in ('x','y','width','height')]
 group=2 if 'Back' in name else 1 if 'Bang' in name or 'Crown' in name else 0
 pts=[]
 for f in (.09,.5,.91):
  v=int(y+h*f)
  def hit(j,u):return mask[((group*8+j)*1024+v)*640+round(u)]>100
  row=[u for u in range(x,x+w) if hit(0,u)]
  u=sum(row)/len(row) if row else x+w/2
  prior=(-8 if group==2 else 7 if group==1 else -3 if 'Long' in name else 3)
  def score(z):
   support=sum(hit(j,320+(u-320)*cos(j*pi/4)+z*930/169*sin(j*pi/4)) for j in range(1,8))
   return support-.047*(z-prior)**2-.1*(z-(pts[-1][2] if pts else prior))**2,support
  z=max([i/4 for i in range(-54,49)],key=score)
  if name.startswith("Hair_Short"):z=estimate(name,len(pts)+1,v,u)
  pts.append(((320-u)*169/930,(981-v)*169/930,z))
  guide.writerow([name,group,len(pts),*pts[-1],score(z)[1]+bool(row)])
 vec=[sub(b,a) for a,b in zip(pts,pts[1:])]
 for t,p in enumerate(frames):
  gain=bounds.get(t,0)
  q=move(move(sub(pts[0],rest['head']),B),rot[t])
  chain=[add(p['head'],q) if gain else pts[0]]
  angles=[]
  for k,v in enumerate(vec):
   lag=move(move(v,B),rot[max(0,t-1-k)])
   cur=move(move(v,B),rot[t])
   gravity=(.09+.23*k) if group!=1 else .045
   if name.startswith("Hair_Short"):gravity=(.015 if k==0 else .07)
   raw=add(mul(cur,.75-gravity),add(mul(lag,.25),mul(v,gravity)))
   dv=mul(unit(add(v,mul(sub(raw,v),gain))),math.hypot(*v))
   chain.append(add(chain[-1],dv))
   err=max(err,abs(dist(chain[-1],chain[-2])-math.hypot(*v)))
   angles.append(math.degrees(math.remainder(angle(dv)-angle(v),2*pi)))
  out.writerow([name,t,*[round(v,8) for pt in chain for v in pt],*map(lambda x:round(x,7),angles)])
print('max cm',err)
