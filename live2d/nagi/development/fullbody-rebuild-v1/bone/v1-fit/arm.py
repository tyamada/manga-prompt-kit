# Refit projected arm directions with fixed lengths. Preserve each wrist subtree.
refs=list(csv.DictReader((D/'../../review/bone-v1-auto/anchors.csv').open(encoding='utf-8-sig')))
controls=list(csv.DictReader((D/'inputs.csv').open()))
scale=930/169
def projected(q):return [-scale*q[0],930-scale*q[1]]
def target(k,i):
 rows=[r for r in refs if r['joint']==k and r['motion']=='wave-v5' and r['artX'] and abs(int(r['total'])-i)<=6]
 w=[math.exp(-.5*((int(r['total'])-i)/1.7)**2) for r in rows]
 return [sum(a*float(r[j]) for r,a in zip(rows,w))/sum(w) for j in ('artX','artY')]
def fit(a,b,x,y,t,sign):
 L=math.dist(a,b)
 u=[-x/scale-a[0],(930-y)/scale-a[1]]
 v=u+[sign*math.sqrt(max(.01,L*L-sum(z*z for z in u)))]
 v=[(1-t)*(b[j]-a[j])+t*v[j] for j in range(3)]
 return [a[j]+L*v[j]/math.hypot(*v) for j in range(3)]
def ease(x):
 z=max(0,min(1,x));return z*z*(3-2*z)
audit=[['total','elbowBefore','elbowAfter','wristBefore','wristAfter','elbowZ','wristZ']]
for i in range(44,76):
 f=frames[i]
 t=ease((i-44)/10)*ease((76-i)/14)
 a,b,c=[f[k+'.R'] for k in ['shoulder','elbow','wrist']]
 e,w=target('elbow.R',i),target('wrist.R',i)
 b1=fit(a,b,*e,t*.88,-1)
 # Interpolate desired wrist in the image plane before solving its depth.
 goal=[(1-t*.78)*v+t*.78*z for v,z in zip(projected(c),w)]
 c1=fit(b1,[b1[j]+c[j]-b[j] for j in range(3)],*goal,1,1)
 f['elbow.R']=b1
 f['pronation.R']=[(u+v)/2 for u,v in zip(b1,c1)]
 for k in N:
  p=k
  while p and p!='wrist.R':p=N[p]['parent']
  if p:f[k]=[v+y-x for v,x,y in zip(f[k],c,c1)]
 audit.append([i,*[math.dist(projected(x),y) for x,y in [(b,e),(b1,e),(c,w),(c1,w)]],b1[2],c1[2]])
table(D/'arm.csv',audit)
table(D/'joints.csv',[['total','maxLengthErrorCm','worst','elbowStepCm','wristStepCm']]+[[i,*max((abs(math.dist(f[k],f[v['parent']])-v['lengthCm']),k) for k,v in N.items() if v['parent']),*[math.dist(f[k],frames[max(0,i-1)][k]) for k in ('elbow.R','wrist.R')]] for i,f in enumerate(frames)])
save(D/'wave-positions.json',{k:[q[k] for q in frames[15:97]] for k in N})
yaw=[(q['nose'][0]-q['head'][0])/10 if 398<=i<=494 else 0 for i,q in enumerate(frames)]
bow=[min(1,abs(q['head'][2]-frames[0]['head'][2])/29) if 198<i<278 else 0 for i,q in enumerate(frames)]
