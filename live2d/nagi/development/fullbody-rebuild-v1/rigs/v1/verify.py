"""Validate key forms read from the two re-opened CMO3 files. No SDK or texture data."""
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
   coords=values(keys,edit.get(p,1 if p.endswith('Open') else 0))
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
  assert max(abs(diff[k]),foot,step,end,gravity)<.02,(mode,t,k,diff[k],end,gravity)
  results.append([t,*source[t],abs(diff[k]),k,foot,step,end,gravity])
  prev=diff
  timeline.append([round(a,4) for k in N for a in vec(j['J'+clean(k)][0])])
  if 127<=t<=133:
   for side in 'RL':
    q=g['Spanelbow'+side]
    audit.append([t,t-105,side,abs(q[7]-q[1]),*[abs(q[i+2]-q[i]) for i in (0,3,6)],abs(g['Cuff'+side][7]-g['Cuff'+side][1])])
 table(folder/'frames.csv',results)
 table(folder/'sleeves.csv',[['total','frame','side','projectedPx','elbowWidth','midWidth','wristWidth','cuffHeight'],*audit])
 checks=[['X','Y','Z','rigidAlignmentErrorPx','shoulderDisplacementPx','longHairDeg','breathKnotGapDelta']]
 for x,y,z in itertools.product((-30,0,30),repeat=3):
  j,_=compose(data,0,{'ParamAngleX':x,'ParamAngleY':y,'ParamAngleZ':z})
  base=j['FaceY'][0];u=unit(z)
  err=0
  for n in ('eye.R','eye.L','brow.R','brow.L','nose','mouth','chin'):
   tag=clean(n);point=j.get('Parallax'+tag,j['J'+tag])[0]
   parallax={'nose':26,'mouth':14,'chin':9}.get(n,0)*x/30
   err=max(err,abs(point-base-u*(F[0][n]-F[0]['head']+parallax)))
  shoulder=max(abs(j['Jshoulder'+s][0]-F[0]['shoulder.'+s]) for s in 'RL')
  hair=max(abs(angle(j['SwinglongHair'+s+'0Root'][1])) for s in 'RL')
  knots=[]
  for b in (-1,1):
   breath,_=compose(data,0,{'ParamBreath':b})
   knots.append(breath['Jribbon'][0]-breath['CollarLift'][0])
  checks.append([x,y,z,err,shoulder,hair,abs(knots[0]-knots[1])])
  assert max(checks[-1][3:])<.02,checks[-1]
 table(folder/'face27.csv',checks)
 for label,start,count,_ in log[1:]+[['all',0,T,'']]:
  motion=read(folder/(label+'.motion3.json'))
  assert {r['Id'] for r in motion['Curves']}=={d[3] for d in data if d[3].startswith(('ParamBoneFrame','ParamPose'))}
  for r in motion['Curves']:
   v=r['Segments']
   assert v[1]==start and v[4]==v[7]==start+count-1 and abs(v[3]*30-count+1)<1e-5
 print(mode,'maxima',*[max(q[i] for q in results[1:]) for i in (3,5,6,7,8)],'area',area,'face',max(q[3] for q in checks[1:]))
 shutil.copyfile(tmp/(name+'.cmo3'),folder/(name+'.cmo3'))
 return timeline,data
bone,bd=test('Bone')
phase,pd=test('Phase3')
assert bone==phase
# Observations serve as visual guides only. Never drive the approved pivots with the artwork residual.
marks={}
rows=[['total','source','frame','id','angle','joint','observedX','observedY','projectedX','projectedY','gap930','method']]
for label,start in clips.items():
 for r in csv.DictReader((S/label/'projection.csv').open(encoding='utf-8-sig')):
  f=int(r['frame']);t=start+f;k=r['joint'];a=int(r['angle'])
  if k not in N or k in ['crown','waist'] or k.startswith('knee.'):continue
  x,y=[r.get('read'+i,r.get('observed'+i)) for i in 'XY']
  if not x or not y:continue
  x,y=float(x),float(y)
  X,Y,Z=frames[t][k];theta=radians(a)
  u=(-X*cos(theta)+Z*sin(theta))*930/169;v=930-Y*930/169
  rows.append([t,label,f,r['id'],a,k,x,y,u,v,hypot(x-u,y-v),r.get('method','')])
  if a==0:marks.setdefault(t,[]).append([clean(k),1024+x*22*169/930,3900+(y-930)*22*169/930])
table(D/'Phase3'/'art-guides.csv',rows)
print('guides',len(rows)-1,len(marks))


save(tmp/'preview-data.json',dict(marks=marks,links={clean(k):clean(v['parent'] or '') for k,v in N.items()},source=source,rig=pd,bone=bone))
(D/'index.html').write_text((D/'preview.tpl').read_text(encoding='utf8').replace('/*PAYLOAD*/',(tmp/'preview-data.json').read_text(encoding='utf8')),encoding='utf8')
