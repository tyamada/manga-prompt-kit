"""Validate key forms read from re-opened Bone rig. No SDK or texture data."""
from build import *
import bisect, itertools, shutil
def parse(path):
 for line in path.read_text(encoding='utf8').splitlines():
  t,k,parent,p,*cols=line.split('\t')
  if t=='P':continue
  yield t,k,parent,p,[list(map(float,x.split(','))) for x in cols]
def cross(a,b):return (a.conjugate()*b).imag
def gridmin(v):
 pts=[complex(x,y) for x,y in zip(v[0::2],v[1::2])]
 return min(cross(pts[j+1]-pts[j],pts[y+3]-pts[y]) for i in [0,1,3,4] for j in (i,i+3) for y in (i,i+1))
def values(keys,t):
 i=bisect.bisect_right(keys,t,key=lambda x:x[0])-1
 assert i>=0
 a=keys[i]
 if t==a[0] or i+1==len(keys):return a[1:]
 b=keys[i+1]
 return [x+(y-x)*(t-a[0])/(b[0]-a[0]) for x,y in zip(a[1:],b[1:])]
def compose(data,t,edit={},warps=False):
 joints={'-':(0j,1+0j)};grids={}
 for kind,k,parent,p,keys in data:
  if kind=='W' and not warps:continue
  if parent in grids:
   def surface(x,y):
    px,py=2*x,2*y
    ix,iy=[min(1,max(0,int(a))) for a in (px,py)]
    i=ix+3*iy;g=grids[parent]
    return sum(g[i+k+3*j]*wx*wy for k,wx in enumerate([1-px+ix,px-ix]) for j,wy in enumerate([1-py+iy,py-iy]))
   coords=values(keys,edit.get(p,t if p=="ParamBoneFrame" else 1 if p.endswith('Open') else 0))
   grids[k]=[surface(x,y) for x,y in zip(coords[::2],coords[1::2])]
   continue
  z,u=joints[parent]
  v=values(keys,edit.get(p,t if p.startswith(('ParamPose','ParamBoneFrame')) else 1 if p.endswith('Open') else 0))
  if kind=='R':joints[k]=(z+complex(*v[:2])*u,u*unit(v[2]))
  else:grids[k]=[z+u*complex(x,y) for x,y in zip(v[::2],v[1::2])]
 return joints,grids
def test(mode):
 name='Nagi'+mode+'V1'
 data=list(parse(tmp/(name+'.readback')))
 folder=D/mode
 area=math.inf
 for d,e in zip(data,parse(tmp/(name+'.tsv')),strict=True):
  assert d[:4]==e[:4]
  for v,w in zip(d[-1],e[-1],strict=True):
   assert all(math.isfinite(x) and abs(x-y)<.0004 for x,y in zip(v,w,strict=True)),d[1]
   if d[0]=='W':area=min(area,gridmin(v[1:]))
 assert area>0
 results=[['total','motion','frame','maxPx','worst','footMaxPx','maxStepErrorPx','warpEndpointPx','gravityDeg']]
 prev={};audit=[];timeline=[]
 for t,f in enumerate(F):
  j,g=compose(data,t,warps=True)
  diff={k:j['J'+clean(k)][0]-point for k,point in f.items()}
  k=max(diff,key=lambda k:abs(diff[k]))
  foot=max(abs(z) for n,z in diff.items() if 'Floor' in n)
  step=max(abs(z-prev.get(n,z)) for n,z in diff.items())
  end=max(abs(g['Span'+clean(n)][7]-f[child]) for n,child in aim.items() if 'Span'+clean(n) in g)
  gravity=max(abs(angle(j['SwinglongHair'+s+'0Root'][1])) for s in 'RL')
  prev=diff
  results.append([t,*source[t],abs(diff[k]),k,foot,step,end,gravity])
 table(D/'projection.csv',results)
 print('max error at 930px',max(r[3] for r in results[1:])*930/3718,'min grid area',area)
test('Bone')
