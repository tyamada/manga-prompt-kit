import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
data=json.loads((D/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
bpy.ops.wm.open_mainfile(filepath=str(D/'Mouth-v6.blend'))
obj=bpy.context.scene.objects['Nagi169_Mouth_v6']
for frame in range(T):
 bpy.context.scene.frame_set(frame)
 for k in K[1:]:
  b=obj.pose.bones[k].tail
  assert norm(P[k][frame]-np.array([b.x,b.z,b.y])*100*S)<.001
  if not k.startswith(('chin','mouth','lipCorner','upperLid','lowerLid')):assert abs(P[k][frame,1]-rest[k][1])<.001
Q=data['localWXYZ']
def step(a):return np.diff(a,axis=0,prepend=a[:1])
def stats(u):return [round(float(np.median(u)),6),round(float(max(u)),6),int(np.argmax(u))]
motion=[['frame','joint','rightCm','upCm','forwardCm','lengthDeltaCm','speedPxPerFrame','accelPxPerFrame2','localRotationStepDeg','localTwistStepDeg']]
summary=[['joint','lengthErrorCm','lockErrorPx']+[m+j for m in ('speed','accel','rotation','twist') for j in ['Median','Max','Frame']]]
for k in K[1:]:
 par=N[k]['parent'];length=abs(norm(P[k]-P[par])/S-N[k]['lengthCm'])
 locked=max(norm(P[k][f]-fixed[0][k]) for f in locks)
 vel=norm(step(P[k]));acc=norm(step(step(P[k])));acc[1]=0
 q=[Quaternion(Q[str(f)][k]) for f in range(T)]
 ang=[0];tw=[0]
 for u,v in zip(q,q[1:]):
  diff=u.inverted()@v
  ang.append(math.degrees(2*math.atan2(norm(np.array(diff)[1:]),abs(diff.w))))
  tw.append(abs(math.degrees(2*math.atan2(diff.y,diff.w))))
 summary.append([k,round(max(length),8),round(locked,7),*stats(vel),*stats(acc),*stats(ang),*stats(tw)])
 for f in range(T):motion.append([f,k,*np.round(P[k][f]/S,7),round(length[f],8),*np.round([vel[f],acc[f],ang[f],tw[f]],5)])
write(D/'continuity.csv',motion);write(D/'summary.csv',summary)
print('length, lock',np.max([r[1:3] for r in summary[1:]],axis=0))
for i in [4,7,10,13]:print([(r[0],r[i:i+2]) for r in sorted(summary[1:],key=lambda r:-r[i])[:3]])

for s in ['.R','.L']:
 for k in ['heelFloor','ballFloor']:
  print(k+s,abs(P[k+s][:,1]).max(),norm(P[k+s]-P[k+s][0]).max())
 print('knee forward',min(P['knee'+s][:,2]-(P['hip'+s][:,2]+P['ankle'+s][:,2])/2))
import struct
# Crown, scale baseline, eye/mouth/chin row and x positions on a 480-wide sheet.
templates=[
 (4,91,60,82,91,[(72,89,0,96,93),(180,188,209,198,197),(300,272,295,284,285),(408,0,393,383,388)]),
 (4,137,44,58,65,[(66,78,0,83,80),(183,182,197,192,191),(296,283,298,290,290),(414,0,404,398,400)]),
 (5,222,27,35,39,[(69,77,0,81,79),(181,178,188,184,183),(299,292,302,296,297),(411,0,404,399,401)]),
 (7,97,64,86,97,[(69,86,0,93,89),(180,186,208,197,194),(300,273,296,284,286),(411,0,396,386,392)]),
 (5,131,41,54,62,[(67,78,0,83,81),(181,180,195,187,186),(299,285,300,293,294),(413,0,404,398,399)]),
 (4,137,41,56,64,[(69,81,0,85,82),(183,183,198,190,189),(297,283,298,290,291),(411,0,401,395,398)]),
 (4,129,39,54,62,[(65,76,0,80,78),(181,181,196,189,187),(299,285,300,293,295),(415,0,404,400,402)])]
crops={(r['id'],int(r['angle'])):r for r in read(A/'../mouth-v1/crops.csv')}
updates={(r['id'],int(r['angle'])):r for r in read(A/'../mouth-v2/crops.csv')}
old=read(A/'../mouth-v5/views.csv')
new={(p['id'],int(p['angle'])):int(p['x']) for p in read(A/'../mouth-v3/crops.csv')}
def fresh(id,a):
 offset=new[id,a]
 if id=='N0075':
  # 480-wide reading, crown to waistband.
  sc=(550-15)*1086/480/339
  return 233*1086/480,15*1086/480,sc,{k:[(x-233)*339/535,(y-15)*339/535] for k,x,y in [('eye.R',177,171),('eye.L',233,170),('mouth',204,226),('chin',205,259)]}
 if id=='N0182':
  cx,t,sole=(366 if a==45 else 875),50,1196
  u,v=(374,419) if a==45 else (826,881)
  pts={'upperLid.R':(u,171 if a==45 else 176),'upperLid.L':(v,172 if a==45 else 175)}
  for side,xy in zip(['.R','.L'],[[(110,120),(105,177),(99,240),(96,273)],[(157,120),(169,177),(181,240),(183,273)]] if a==45 else [[(314,120),(303,177),(294,240),(290,273)],[(362,120),(368,177),(379,240),(381,273)]]):
   for k,(x,y) in zip(['shoulder','elbow','wrist','ringTip'],xy):pts[k+side]=x*1254/480,y*1254/480
 else:
  cx,t,sole=(374 if a==90 else 880),21,1208
  pts=({'eye.R':(415,138),'mouth':(426,190),'chin':(417,213)} if a==90 else {'eye.L':(839,138),'mouth':(826,190),'chin':(835,213)})
 sc=(sole-t)/930
 return cx-offset,t,sc,{k:[(x-cx)/sc,(y-t)/sc] for k,(x,y) in pts.items()}
replacements={(r['id'],int(r['angle'])):int(r['x']) for r in read(A/'../mouth-v4/crops.csv')}
def revised(id,a,w):
 offset=replacements[id,a]
 if id=='N0186':
  cx,t,sc,pts=fresh(id,a)
  # Read iris separately from the centre of the visible eye.
  side='.R' if a==90 else '.L'
  for key,u in [('eye',411 if a==90 else 842),('pupil',414 if a==90 else 839)]:
   pts[key+side]=[(u-offset-cx)/sc,(146-t)/sc]
  return cx,t,sc,pts
 if id=='N0057':
  fac=w/480;t=24;cx=230;sc=370/152
  pts={'eye.R':(140,256),'eye.L':(237,252),'chin':(186,394),'mouth':(180,346)}
 elif id in ('N0067','N0068','N0069'):
  h=int(id[1:])-67
  fac=1;t=21;cx=358+offset;sc=676/339
  pts={'eye.R':(offset+375,220+h*2),'eye.L':(offset+434,222+h),'chin':(offset+405,330),'mouth':(offset+414,290)}
 else:
  h=int(id[1:])-70
  fac=1;t=27;cx=351+offset;sc=721/339
  pts={'chin':(cx+61,362),'mouth':(cx+79,322),'bow.R':(cx+80,451),'bow.L':(cx+80,451)}
  if h<2:pts['upperLid.R']=(cx+52,251)
  else:pts['eye.R']=(cx+59,244)
 return cx*fac-offset,t*fac,sc*fac,{k:[(x-cx)/sc,(y-t)/sc] for k,(x,y) in pts.items()}
changed={(r['id'],int(r['angle'])) for r in read(A/'../mouth-v5/crops.csv')}
def remark(id,a,width):
 n=int(id[1:]);fac=1
 if n==42:
  # Same collar reference and crown-chin normalisation as the N0057 bust.
  fac=width/480;cx=230;t=24;sc=369/152
  pts={'eye.R':(155,262),'eye.L':(254,260)}
 elif a==45:
  fac=width/480;cx=250;t=13;sc=537/339
  pts={'eye.R':(260,169),'eye.L':(311,170),'chin':(281,255),'mouth':(294,223)}
 elif n<=72:
  t=32;cx=351;sc=706/339
  pts={'chin':(428,349),'mouth':[(443,310),(441,311),(439,313)][n-70],'bow.R':(437,448),'bow.L':(437,448)}
  if n<72:pts['upperLid.R']=(410,246)
  else:pts['eye.R']=(410,240)
 else:
  t=27;cx=351;sc=718/339
  pts={'chin':(424,361),'mouth':[(442,315),(438,316),(440,317)][n-73],'eye.R':(410,234),'bow.R':(439,452),'bow.L':(439,452)}
 return cx*fac,t*fac,sc*fac,{k:[(x-cx)/sc,(y-t)/sc] for k,(x,y) in pts.items()}
six={(r['id'],int(r['angle'])) for r in read(A/'crops.csv')}
def measured(id,a,width):
 n=int(id[1:]);fac=width/480
 if n==57:
  t=25;cx=240;sc=(394-t)/152
  pts={'eye.R':(243,252),'eye.L':(340,257),'chin':(294,394),'mouth':(304,347)}
 elif n==186:
  t=39;cx=189;sc=(918-t)/930
  pts={'eye.R':(153,133),'eye.L':(190,132),'chin':(174,181),'mouth':(171,165)}
  for side,xy in zip(['.R','.L'],[[(149,241),(130,357),(107,480),(103,550)],[(253,241),(264,357),(276,483),(282,552)]]):
   for k,(x,y) in zip(['shoulder','elbow','wrist','ringTip'],xy):pts[k+side]=x,y
 elif n==78:
  cx=200;t=10;sc=(530-t)/339
  pts={'eye.L':(170,157),'chin':(148,241),'mouth':(139,210)}
 else:
  fac=1;t=23;cx=[304,257,217][n-70];sc=784/339
  pts={'chin':(cx-70,375),'mouth':(cx-87,333 if n==70 else 336),'bow.R':(cx-50,414),'bow.L':(cx-50,414)}
  if n<72:pts['upperLid.L']=(cx-56,259)
  else:pts['eye.L']=(157,252)
 return cx*fac,t*fac,sc*fac,{k:[(x-cx)/sc,(y-t)/sc] for k,(x,y) in pts.items()}
crops.update(updates)
def observe(id,a,width):
 n=int(id[1:]);blink=n in (41,42,182);closed=n in (41,70,71,182)
 if a:
  r=crops[id,a];i,j,k=[int(r[x]) for x in ('sheet','row','column')]
  t,b,e,m,c,cols=templates[min(i,6)];x,u,v,z,l=cols[k]
  if (id,a) in updates:
   if i==0:
    x,u,v,z,l={90:(72,89,0,96,93),-90:(408,0,393,383,388),45:(180,182,205,192,192),-45:(300,277,302,290,292)}[a]
    m=83 if n==58 else 81
   if i==2:
    j=0;t,b,e,m,c=19,458,63,79,88
    x,u,v,z,l={45:(140,143,160,155,151),-45:(335,315,331,321,326)}[a]
   if i==5:
    m=55+j*.5
   if i==7:
    t,b,e,m,c=2,133,39,53,60
    x,u,v,z,l=[(69,80,0,84,82),(185,184,198,193,191),(298,282,298,290,291),(411,0,399,394,397)][k]
  fac=float(r['factor']);sc=fac*(b-t)/(930 if i==2 else 152 if i in (0,3) else 339)
  cx=x*fac-int(r['x']);top=(t+j*(240 if i==2 else 160))*fac-int(r['y'])
  if closed:e+=2 if i!=2 else 1
  if n==58:c+=2
  if n==78 and i!=7:c+=1
 else:
  fac=width/150;x=75;cx=width/2;u,v,z,l=63,87,75,75
  if n>=180:t,e,m,c=12,35,43,48;sc=fac*218/930;u,v=70,80
  elif n>=67:t,e,m,c=22,64,80,89;sc=fac*149/339;u,v=65,86
  else:t,e,m,c=5,56,75,86;sc=fac*81/152
  if closed:e+=3 if n<180 else 1
  top=t*fac
 obs={}
 for name,xx,yy in [('eye.R',u,e),('eye.L',v,e),('mouth',z,m),('chin',l,c)]:
  if not xx or blink and name in ('mouth','chin'):continue
  if name.startswith('eye'):
   if n in (55,56):continue
   if closed:name='upperLid'+name[-2:]
  obs[name]=[(xx-x)*fac/sc,(yy-t)*fac/sc]
 if n==186 and abs(a)==45:
  for side,pts in zip(['.R','.L'],[[(110,120),(105,177),(99,240),(96,273)],[(157,120),(169,177),(181,240),(183,273)]] if a==45 else [[(314,120),(303,177),(294,240),(290,273)],[(362,120),(368,177),(379,240),(381,273)]]):
   for k,(xx,yy) in zip(['shoulder','elbow','wrist','ringTip'],pts):obs[k+side]=[(xx-x)*fac/sc,(yy-t)*fac/sc]
 return cx,top,sc,obs
lines=[['slot','angle','x','y','parentX','parentY','type','flag']]
manifest=[['id','frame','seconds','combined','total','class','angle','path','hash','cx','top','scale']]
errors=[['frame','id','angle','joint','x','y','readX','readY','difference','method']]
sheets=[];summ=[['frame','id','views',*features]]
for i,r in enumerate(rows):
 id=r['id'];f=int(r['frame'])
 info=dict(id=id,f=f,views=[]);sheets.append(info)
 for j,a in enumerate([90,45,0,-45,-90]):
  path=r['path'] if not a else ('' if (id,a) in six else '../mouth-v5/' if (id,a) in changed else '../mouth-v4/' if (id,a) in replacements else '../mouth-v3/' if (id,a) in new else '../mouth-v2/' if (id,a) in updates else '../mouth-v1/')+f'art/{id}-{a}.png'
  kind='正面' if not a else '追加'
  data0=(A/path).read_bytes();sha=hashlib.sha256(data0).hexdigest();width,height=struct.unpack('>II',data0[16:24])
  if (id,a) not in six:assert sha==old[5*i+j]["hash"]
  if not a:assert sha==r['hash']
  cx,top,sc,targets=measured(id,a,width) if (id,a) in six else remark(id,a,width) if (id,a) in changed else revised(id,a,width) if (id,a) in replacements else fresh(id,a) if (id,a) in new else observe(id,a,width)
  manifest.append([id,f,round(f/30,3),f+504,round((f+504)/30,3),kind,a,path or '',sha,cx,top,sc])
  coords=[];xy={};diff={}
  for k in K:
   val=proj(P[k][f],a);xy[k]=val;par=N[k]['parent']
   uv=targets.get(k);flag=-1;err=''
   if uv:
    err=round(norm(val-uv),3);flag=int(err>10);diff[k]=err
   errors.append([f,id,a,k,*np.round(val,3),*(np.round(uv,3) if uv else ['','']),err,('height' if k in ['waist','crown'] else kind) if uv else ''])
   coords.append([*np.round(val,3),flag]+(list(np.round(uv,3)) if uv else []))
   if par and par!='floor':lines.append([i,a,*np.round(val,3),*np.round(xy[par],3),N[k]['group'],flag])
  if not a:summ.append([f,id,5,*[diff.get(k,'') for k in features]])
  info['views'].append(dict(path='../../artwork/mouth-v6/'+path,w=width,h=height,cx=cx,t=top,s=sc,points=coords) if path else None)
write(D/'projection.csv',errors);write(D/'frames.csv',summ);write(D/'lines.csv',lines);write(A/'views.csv',manifest)
seq=dict(inputs=list(zip(X,E)),sheets=sheets,names=K,groups=[N[k]['group'] for k in K],parent=[K.index(N[k]['parent']) if k!='floor' else -1 for k in K],frames=[np.round([P[k][f] for k in K],4).tolist() for f in range(T)])
if (D/'viewer.tpl').exists():(D/'index.html').write_text((D/'viewer.tpl').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(seq,separators=(',',':'))),encoding='utf8')
