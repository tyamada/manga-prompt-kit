"""Build fresh rig controls solely from the accepted six motion sources. Python 3.10+."""
from pathlib import Path
import csv, json, math, hashlib, cmath, sys
from math import pi, atan2, degrees, radians, sin, cos, hypot
D=Path(__file__).resolve().parent
S=D.parent.parent/'skeleton'
tmp=Path(sys.argv[1])
clips=dict(zip('wave-v5 explain-v2 bow-v6 shift-v5 turn-v3 mouth-v6'.split(),[15,105,198,287,398,504]))
def read(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def table(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
N=read(S/'common-v6/skeleton.json')['poses'][0]['nodes']
T=567
frames=[{k:v['cm'] for k,v in N.items()} for _ in range(T)]
source=[('idle',0)]*T
log=[['motion','start','count','sha256']]
for label,start in clips.items():
 path=S/label/'motion.json'
 data=read(path)
 assert data['fps']==30 and data['units']=='cm' and data['nodes'].keys()==N.keys()
 log.append([label,start,data['frames'],hashlib.sha256(path.read_bytes()).hexdigest()])
 for f in range(data['frames']):
  assert source[start+f][0]=='idle'
  frames[start+f]={k:v[f] for k,v in data['positions'].items()}
  source[start+f]=(label,f)
exec((D/'arm.py').read_text(encoding='utf8'))
def xy(q):return complex(1024-22*q[0],3900-22*q[1])
F=[{k:xy(v) for k,v in row.items()} for row in frames]
def vec(z):return [z.real,z.imag]
def unit(a):return cmath.exp(1j*radians(a))
def delta(v):return (v+180)%360-180
def angle(z):return degrees(cmath.phase(z))
def clean(s):return s.replace('.','')
def group(k):
 a=k.split('.')[0]
 if N[k]['group']=='finger':return 'Fingers'+k[-1]
 if a in 'clavicle girdle shoulder elbow wrist palm pronation'.split():return 'Arm'+k[-1]
 if a in 'hip knee ankle foot toe heelFloor ballFloor'.split():return 'Leg'+k[-1]
 if a in 'jaw chin mouth lipCorner'.split():return 'Mouth'
 if a in 'eye pupil gaze brow upperLid lowerLid'.split():return 'Eyes'
 if a in 'fringe shortHair longHair sideBack backHair'.split():return 'Hair'
 if a in 'head ear nose crown'.split():return 'Head'
 return 'Body'
# Every joint has one rotating coordinate frame. Warp layers branch at that pivot.
aim=dict(pelvis='lumbar',lumbar='chest',chest='neck',neck='head',head='crown',jaw='chin')
for k,n in N.items():
 if '.' not in k:continue
 a,s=k.split('.')
 b=dict(clavicle='girdle',girdle='shoulder',shoulder='elbow',elbow='wrist',wrist='palm',palm='middleMCP',hip='knee',knee='ankle',ankle='foot',foot='toe').get(a)
 if b:aim[k]=b+'.'+s
 if n['group']=='finger' and n['parent']!='palm.'+s:aim[n['parent']]=k
A={}
for k,n in N.items():
 par=n['parent']
 if k not in aim:
  A[k]=A.get(par,[0.]*T)
  continue
 a=[]
 for f in F:
  d=f[aim[k]]-f[k]
  u=angle(d)-90
  if a:u=a[-1]+delta(u-a[-1])
  a.append(u)
 A[k]=a
# Continuous angles in each gesture; use the same resting revolution between gestures.
for k,a in A.items():
 if k in aim:
  for i in range(T):
   if source[i][0]=='idle':a[i]=a[0]
def grid(width,height,x=0,y=0,taper=0,rounding=0,shear=0,arc=0):
 pts=[]
 for j in (0,.5,1):
  for i in (-1,0,1):
   pts.extend([x+i*width/2*(1+taper*(2*j-1)+rounding*4*j*(1-j))+shear*(j-.5),y+height*j+arc*(1-i*i)])
 return pts
def rig(mode):
 manual=mode=='Phase3'
 params={};defs=[];ids=set();link={};tracks=[]
 def param(p,label,lo=-1,hi=1,base=0):
  if p not in params:params[p]=(label,lo,hi,base)
  return p
 def add(kind,id,parent,p,values):
  assert parent=='-' or parent in ids,parent
  assert id not in ids,id
  ids.add(id)
  if len(values)==1:p='-'
  defs.append([kind,id,parent,p,values])
  return id
 def local(id,parent,p,fun,limit=1,kind='R'):
  return add(kind,id,parent,param('Param'+p,p,-limit,limit),[ [v,*fun(v/limit)] for v in (-limit,0,limit)])
 def track(kind,id,parent,k,vals):
  p='Param'+('Pose'+group(k) if manual else 'BoneFrame')
  vals=[[round(x,4) for x in row] for row in vals]
  keys=[[i,*v] for i,v in enumerate(vals) if i==0 or v!=vals[i-1] or i+1<T and v!=vals[i+1]]
  if len(keys)>1:
   if keys[-1][0]<T-1:keys.append([T-1,*vals[-1]])
   param(p,p[5:],0,566,0)
   if p not in tracks:tracks.append(p)
  return add(kind,id,parent,p,keys)
 def tip(id,parent,p,extent,w,h,lean=0):
  root=local(id+'Root',parent,p,lambda v:[0,0,extent*v*.18])
  mid=local(id+'Mid',root,p,lambda v:[lean*h*.45,h*.45,extent*v*.32])
  end=local(id+'End',mid,p,lambda v:[lean*h*.35,h*.35,extent*v*.5])
  for num,(z,t) in enumerate([(root,.45),(mid,.35),(end,.2)]):
   local(id+'Shape'+str(num),z,p,lambda v:grid(w,t*h,shear=v*w*.12,taper=-.15),kind='W')
 for k,n in N.items():
  par=n['parent'];a=k.split('.')[0];s=k[-1] if '.' in k else ''
  name=clean(k)
  parent=link.get(par,'-')
  if par=='head' and a not in ['backHair','fringe','shortHair','longHair','sideBack','crown']:parent='FaceY'
  if k=='ribbon':parent='CollarLift'
  vals=[]
  for i,f in enumerate(F):
   theta=A[par][i] if par else 0
   z=(f[k]-f.get(par,0))*unit(-theta)
   vals.append([*vec(z),A[k][i]-theta])
  r=track('R','J'+name,parent,k,vals)
  if a in ('pelvis','chest','neck','head','shoulder','elbow','wrist','hip','knee','ankle','clavicle','palm'):
   p={'head':'AngleZ','chest':'BodyAngleZ'}.get(a,'Trim'+name)
   r=local('Edit'+name,r,p,lambda t:[0,0,t*30],30)
  if a=='floor':
   r=local('RootX',r,'RootX',lambda t:[240*t,0,0])
   r=local('RootY',r,'RootY',lambda t:[0,128*t,0])
  if a=='chest':
   r=local('Pitch',r,'BodyAngleY',lambda t:[0,-54*t,0],30)
   track('W','PitchShape',r,k,[grid(590,520-26*t,0,-230+26*t,taper=.03*t) for t in bow])
  if manual and a in ('girdle','shoulder','elbow','wrist','hip','knee','ankle','head','chest','palm'):
   r=local('OffsetX'+name,r,'OffsetX'+name,lambda t:[32*t,0,0])
   r=local('OffsetY'+name,r,'OffsetY'+name,lambda t:[0,32*t,0])
  if n['group']=='finger' and a.endswith(('MCP','CMC','PIP','DIP','IP')):
   digit=next(d for d in ['thumb','index','middle','ring','little'] if a.startswith(d))
   r=local('Flex'+name,r,'Flex'+digit+s,lambda t:[0,0,t*(18 if a.endswith(('MCP','CMC')) else 27)])
  link[k]=r
  if a=='head':
   # Local tilt around the head pivot; separate yaw/pitch offsets before face features.
   x=local('FaceX',r,'AngleX',lambda t:[-54*t,0,0],30)
   local('FaceY',x,'AngleY',lambda t:[0,44*t,0],30)
   track('W','FaceOutlineX','FaceY',k,[grid(382,480,-24*t,-275,shear=-t*32,taper=t*.07) for t in yaw])
   track('W','FaceOutlineY','FaceOutlineX',k,[grid(1,1-.08*t,.5,.065*t,arc=.02*t) for t in bow])
  if a=='collar':
   local('CollarLift',r,'Breath',lambda t:[0,11*t,0])
   local('CollarShape','CollarLift','AngleX',lambda t:grid(360,120,0,-40,shear=t*25),30,'W')
  if a=='chest':
   local('ChestBreath','PitchShape','Breath',lambda t:grid(1+.015*t,1+.023*t,.5,0),kind='W')
   local('ChestYaw',r,'BodyAngleX',lambda t:grid(590,520,0,-230,shear=80*t,taper=t*.1),30,'W')
  if a=='waist':
   track('W','Belt',r,k,[grid(495,88,0,-44,arc=-55*min(1,abs(f['chest'][2]-f['pelvis'][2])/18)) for f in frames])
  if a in ('shoulder','elbow','hip','knee','palm','chest','wrist','lumbar','foot','ankle') or n['group']=='finger' and k in aim:
   b=aim[k];w={'shoulder':160,'elbow':146,'hip':190,'knee':135,'chest':580,'lumbar':495,'wrist':70,'palm':99,'foot':94,'ankle':80}.get(a,19)
   shapes=[];cuffs=[]
   for i,f in enumerate(F):
    dz=(frames[i][b][2]-frames[i][k][2])/max(.01,N[b]['lengthCm'])
    dz=max(-1,min(1,dz));h=max(.25,abs(f[b]-f[k]))
    shapes.append(grid(w,h,taper=.16*dz,rounding=.12*abs(dz)))
    cuffs.append(grid(w,20+80*abs(dz),0,h-(10+40*abs(dz)),arc=12*dz))
   track('W','Span'+name,r,k,shapes)
   if a=='elbow':
    track('W','Cuff'+s,r,k,cuffs)
    twist=[]
    for i,q in enumerate(frames):
     # Radial-ulnar depth difference indicates the facing of the palm.
     turn=max(-1,min(1,(q['indexMCP.'+s][2]-q['littleMCP.'+s][2])/7))
     h=abs(F[i][b]-F[i][k])
     twist.append(grid(90,h*.72,turn*18,h*.14,shear=turn*32,taper=turn*.12))
    track('W','SleeveSeam'+s,r,k,twist)
    local('ForearmTwist'+s,'Span'+name,'Twist'+s,lambda v:grid(1,1,.5,shear=v*.23),kind='W')
   if a=='shoulder':local('Sleeve'+s,'Span'+name,'SleeveWidth'+s,lambda v:grid(1+.2*v,1,.5,rounding=.1),kind='W')
  if a in ('heelFloor','ballFloor'):local('Plant'+name,r,'Sole'+s,lambda v:grid(105,24,0,-24+5*v),kind='W')
  if a in ('ear','nose','brow','eye','upperLid','lowerLid','lipCorner','mouth','chin','jaw','pupil'):
   w,h={'ear':(62,106),'nose':(38,54),'eye':(115,73),'pupil':(48,62),'mouth':(111,47),'chin':(158,49),'jaw':(360,200)}.get(a,(104,24))
   if a in ('nose','eye','ear','mouth','brow','chin','lipCorner','upperLid','lowerLid'):
    depth={'nose':26,'mouth':14,'chin':-9,'lipCorner':14,'ear':-48}.get(a,0)
    if depth:r=local('Parallax'+name,r,'AngleX',lambda t:[-depth*t,0,0],30)
   if a=='pupil':
    r=local('GazeX'+s,r,'EyeBallX',lambda t:[t*17,0,0])
    r=local('GazeY'+s,r,'EyeBallY',lambda t:[0,-t*12,0])
   if a=='mouth':
    r=local('Smile',r,'MouthForm',lambda t:[0,t*4,0])
   if a in ('eye','upperLid','lowerLid'):
    if a=='eye':
     # Use the 3D lid separation to avoid interpreting yaw as a blink.
     span=[math.dist(q['upperLid.'+s],q['lowerLid.'+s]) for q in frames]
     drive=[min(1,max(.025,round((v-min(span))/max(.001,span[0]-min(span)),4))) if span[0]-min(span)>.01 else 1 for v in span]
     r=track('W','EyeAperture'+s,r,k,[grid(w,h*v,0,-h*v/2) for v in drive])
    p=param('ParamEye'+s+'Open','Eye'+s+'Open',0,1,1)
    add('W','Lid'+name,r,p,[[v,*(grid(1,max(.02,v),.5,.49*(1-v)) if a=='eye' else grid(w,h,0,-h/2+(1-v)*{'upperLid':-23,'lowerLid':12}[a]))] for v in (0,.5,1)])
   elif a=='mouth':
    # Automatic opening belongs to the skeleton input. The manual shape is a separate child grid.
    span=[math.dist(q['nose'],q['chin']) for q in frames]
    drive=[max(0,min(1,round((v-span[0])/(max(span)-span[0]),4))) for v in span]
    r=track('W','JawAperture',r,k,[grid(111,16*v,0,-8*v) for v in [1-.55*math.sin(pi*float(row['ParamMouthOpenY'])) for row in controls]])
    p=param('ParamMouthOpenY','MouthOpenY',0,1,0)
    add('W','OpenMouth',r,p,[[v,*grid(1-.12*v,1+2*v,.5,-.5*v)] for v in (0,.5,1)])
   else:
    p={'brow':'Brow'+s+'Y','lipCorner':'MouthForm'}.get(a,'AngleX')
    local('Shape'+name,r,p,lambda t:grid(w,h,0 if a in ('brow','lipCorner') else -t*12,-h/2+(t*15 if a in ('brow','lipCorner') else 0),shear=4*t),1 if p!='AngleX' else 30,'W')
  if a in ('backHair','fringe','shortHair','longHair','sideBack','bow','skirt','ribbon'):
   if a=='longHair':
    r=track('R','Gravity'+s,r,k,[[0,0,-delta(A[k][i]-A[k][0])] for i in range(T)])
    r=local('CounterZ'+s,r,'AngleZ',lambda t:[0,0,-30*t],30)
   for j in range(2 if a in ('fringe','backHair','ribbon') else 1):
    size={'fringe':(100,235 if j else 155),'shortHair':(76,277),'longHair':(94,940),'backHair':(240,1150),'skirt':(335,720),'bow':(95,95),'ribbon':(59,246)}.get(a,(120,970))
    base=add('R','Base'+name+str(j),r,'-',[[0,(j-.5)*size[0] if a in ('fringe','backHair','ribbon') else 0,0,-A[k][0]]])
    tip('Swing'+name+str(j),base,'Swing'+name+str(j),15,*size)
 # Timeline input drives the inspected pose only. Independent local controls remain at rest.
 name='Nagi'+mode+'V1'
 folder=tmp/mode;folder.mkdir(exist_ok=True)
 rows=[['P',k,*v] for k,v in params.items()]
 for kind,id,parent,p,keys in defs:
  rows.append([kind,id,parent,p,*[','.join(str(round(x,5)) for x in v) for v in keys]])
 (tmp/(name+'.tsv')).write_text(''.join('\t'.join(map(str,row))+'\n' for row in rows),encoding='utf8')
 table(folder/'parameters.csv',[['id','label','min','max','reset','role']]+[[k,*v,'pose' if k in tracks else 'local'] for k,v in params.items()])
 table(folder/'tree.csv',[['id','parent','type','input','keys','restX','restY','minX','maxX','minY','maxY','minAngle','maxAngle']]+
 [[id,parent,kind,p,len(keys),*next(v[1:3] for v in keys if v[0]==(params[p][-1] if p!='-' else 0)),*[func(v[i] for v in keys) for i in range(1,4 if kind=='R' else 3) for func in (min,max)]] for kind,id,parent,p,keys in defs])
 print(name,len(params),len(defs),sum(len(q[-1]) for q in defs),flush=True)
 for label,start,count,_ in log[1:]+[['all',0,T,'']]:
  curves=[]
  for p in tracks:
   curves.append(dict(Target='Parameter',Id=p,Segments=[0,start,0,round((count-1)/30,8),start+count-1,0,round(count/30,8),start+count-1]))
  save(folder/(label+'.motion3.json'),dict(Version=3,Meta=dict(Duration=round(count/30,8),Fps=30,Loop=False,AreBeziersRestricted=True,CurveCount=len(curves),TotalSegmentCount=2*len(curves),TotalPointCount=3*len(curves),UserDataCount=0,TotalUserDataSize=0,FadeInTime=0,FadeOutTime=0),Curves=curves,UserData=[]))
rig('Bone')
table(tmp/'pivots.csv',[['id','parent','x','y','depthCm','group']]+[['J'+clean(k),'J'+clean(v['parent']) if v['parent'] else '-',*vec(F[0][k]),v['cm'][2],group(k)] for k,v in N.items()])
