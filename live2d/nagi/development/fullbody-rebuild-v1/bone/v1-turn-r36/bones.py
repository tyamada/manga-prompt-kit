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
   raw=add(mul(cur,.75-gravity),add(mul(lag,.25),mul(v,gravity)))
   dv=mul(unit(add(v,mul(sub(raw,v),gain))),math.hypot(*v))
   chain.append(add(chain[-1],dv))
   err=max(err,abs(dist(chain[-1],chain[-2])-math.hypot(*v)))
   angles.append(math.degrees(math.remainder(angle(dv)-angle(v),2*pi)))
  out.writerow([name,t,*[round(v,8) for pt in chain for v in pt],*map(lambda x:round(x,7),angles)])
print('max cm',err)
