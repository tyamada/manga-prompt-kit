import csv,numpy as np
from pathlib import Path
p=Path(__file__).parent
def read(n):return list(csv.reader((p/(n+'.csv')).read_text(encoding='utf-8-sig').splitlines()))[1:]
a=read('fingers')
assert len(a)==5670
j=read('segments')
r=read('motion')
t=read('twist')
ro=read('finger-roll')
out=[['F','動作','秒','区分','原画案数','指の目視点数','関節最大移動','関節最大二階差分','指節最大方向変化','上腕最大ひねり変化','前腕最大ひねり変化','最大傾斜変化','次への最大移動','指ひねり最大変化','指の面の最大変化']]
x=np.array([w[6:9]for w in r],float).reshape(567,10,3)
h=np.array([w[7:10]for w in j],float).reshape(567,28,3)
base=np.array([w[5:8]for w in a],float).reshape(567,2,5,3)
rad=np.linalg.norm(base-x.reshape(567,2,5,3)[:,:,2,None,:],axis=-1)
assert abs(rad-rad[0]).max()<.00005
pos=np.concatenate([x,h,base.reshape(567,10,3)],1)
delta=pos-np.roll(pos,1,axis=0)
vel=np.linalg.norm(delta,axis=-1).max(1)
acc=np.linalg.norm(delta-np.roll(delta,1,axis=0),axis=-1).max(1)
tilt=np.array([w[12]for w in r if w[12]],float).reshape(567,-1)
dt=abs(tilt-np.roll(tilt,1,axis=0)).max(1)
arts=read('art')
for i in range(567):
 q=r[10*i]
 assert np.max(abs(h[i,[1,4,7,10,13,15,18,21,24,27]]-np.array([w[8:11]for w in a[i*10:i*10+10]],float)))<.00002
 out.append(q[:3]+[q[4],sum(w[0]==str(i) for w in arts)//10,sum(bool(w[-2]) for w in a[10*i:10*i+10])]+[round(float(v),5) for v in [vel[i],acc[i],max(float(w[12]) for w in j[i*28:i*28+28]),*[max(abs(float(w[k]))for w in t[i*2:i*2+2])for k in [11,12]],dt[i],vel[(i+1)%567],*[max(abs(float(w[k]))for w in ro[i*28:i*28+28])for k in [9,13]]]])
with (p/'continuity.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(out)
print('art / tips',sum(r[4] for r in out[1:]),sum(r[5] for r in out[1:]))
for b in [read('../reach-fit/fingers'),a]:
 print(np.mean([float(w[-2])for w in b if w[-2]]),[max((float(w[k]),w[0]) for w in b if w[4]=='親指' and int(w[0])<=96)for k in [12,13,14]])
for i in np.where(np.roll([w[1]for w in out[1:]],1)!=np.array([w[1]for w in out[1:]]))[0]:assert vel[i]==0

for m in dict.fromkeys(row[1]for row in out[1:]):
 rr=[row for row in out[1:]if row[1]==m]
 print(m, np.round(np.array([row[6:]for row in rr]).max(0),2))

assert np.max(abs(np.array([w[5:11] for w in read('../reach-fit/fingers') if w[1]=='待機'],float)-np.array([w[5:11] for w in a if w[1]=='待機'],float)))<.00002
print('thumb change',max(abs(rad-rad[0]).ravel()))

scaleSource=read('../digits/motion')
old=read('../reach-fit/motion')
for u,b in zip(old,r):
 if u[1]=='待機' or u[0]=='130' or int(u[0])>=279:
  assert u[6:9]==b[6:9]
assert len(ro)==15876 and len(arts)==2290
for row in ro:
 assert np.isclose(np.linalg.norm(np.array(row[10:13],float)),1,atol=.00002)

# The projected wrist-elbow distance on each image plane.
rows=[['本人側','比較方向','参照長','前','後','前の絶対差','後の絶対差']]
for k,side in enumerate('RL'):
 aux=[w for w in read('oblique') if w[0]==side]
 art=[w for w in arts if w[0]=='240' and w[3]==side and w[6] in ('肘','手首')]
 for table,cols,scale,name in [(art,(7,9),1,'正面袖目印'),(aux,(2,4,6),((float(scaleSource[2400+5*k+1][7])-float(scaleSource[2400+5*k][7]))/163),'斜め補助絵')]:
  q=[np.linalg.norm(np.diff(np.array([w[c:c+2]for w in table],float),axis=0))*scale for c in cols]
  if len(q)==2:q.insert(1,float(old[2400+5*k+2][11]))
  rows.append([side,name,*np.round([*q,abs(q[0]-q[1]),abs(q[0]-q[2])],4)])
  print(rows[-1])
with (p/'shortening.csv').open('w',encoding='utf-8-sig',newline='')as fp:csv.writer(fp,lineterminator='\n').writerows(rows)

vis=read('surface')
assert len(vis)==42
for kind in ['調整用','照合のみ']:
 subset=[w for w in vis if w[7]==kind]
 print(kind,len(subset),sum(int(w[-2])for w in subset),sum(int(w[-1]) for w in subset))
for k in ['手を振る','説明','お礼']:
 chk=[u for u in read('digit-check') if u[1]==k and u[-1]]
 print(k,len(chk),np.mean(np.array([u[-2:]for u in chk],float),0))

sides=read('nails')
assert len(sides)==20
for kind in ['待機側面','待機斜め','お礼斜め']:
 rows=[w for w in sides if w[4]==kind]
 print(kind,len(rows),sum(int(w[-2])for w in rows),sum(int(w[-1])for w in rows))
# Local skeletal motion, reference orientation and world directions differ.
baseline=read('../reach-fit/segments')
for a0,a1 in zip(baseline,j):
 if a1[1]=='待機':
  assert a0[7:10]==a1[7:10]
for a0,a1 in zip(read('../reach-fit/finger-roll'),ro):
 if a1[1]=='待機':assert float(a1[8])==float(a0[8])==0.

# Previous vs new motion over exactly the same 30 Hz windows.
comp=[['動作','開始F','終了F','版','右親指最大移動','右親指最大二階差分','右親指二階差分RMS','上腕最大ひねり差','前腕最大ひねり差','指節最大方向差','指節最大面方向差']]
for lo,hi in [(49,56),(71,77),(15,96),(113,130),(148,188),(105,189),(198,278),(287,389),(398,494),(504,566)]:
 for folder,tag in [('../reach-fit/','前'),('','後')]:
  digits0=read(folder+'fingers')
  vals=np.array([w[8:11] for w in digits0[::10]],float)
  speed=np.diff(vals,axis=0,prepend=vals[:1])
  acc=np.diff(speed,axis=0,prepend=speed[:1])
  ix=slice(lo,hi+1)
  cont=np.array([w[8:15] for w in read(folder+'continuity')[ix]],float)
  maxima=cont.max(0)
  comp.append([digits0[lo*10][1],lo,hi,tag,*np.round([np.linalg.norm(speed[ix],axis=1).max(),np.linalg.norm(acc[ix],axis=1).max(),np.sqrt((acc[ix]**2).sum(1).mean()),*maxima[[1,2,0,6]]],5)])
with (p/'changes.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(comp)

# Compare projected span between fingertips. Only use visible points.
fan=[['F','動作','秒','指1','指2','絵の間隔','前','後','前の絶対差','後の絶対差']]
oldTips=read('../reach-fit/fingers')
for i in range(567):
 for j0,j1 in [(0,4),(1,4),(1,2),(2,3),(3,4),(2,4)]:
  pair=[i*10+j0,i*10+j1]
  if any(not a[k][16] for k in pair):continue
  widths=[np.linalg.norm(np.subtract(*[np.array(arr[k][col:col+2],float) for k in pair])) for arr,col in [(a,16),(oldTips,8),(a,8)]]
  fan.append(a[pair[0]][:3]+[a[k][4] for k in pair]+list(np.round([*widths,*abs(np.subtract(widths[1:],widths[0]))],4)))
with (p/'spread.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(fan)
for f in (51,54,56):
 points=[w[-2:] for w in fan if w[0]==str(f)]
 print(f,'span MAE',np.mean(points,axis=0))
for name in ['motion','segments','fingers','twist','finger-roll']:
 prior=read('../reach-fit/'+name)
 current=read(name)
 for m0,m1 in zip(prior,current):
  if m0[1]=='待機':
   cols={'motion':slice(6,9),'segments':slice(7,10),'fingers':slice(5,11),'twist':slice(7,11),'finger-roll':slice(10,13)}[name]
   assert np.allclose(np.array(m0[cols],float),np.array(m1[cols],float),atol=.00002,equal_nan=True) if name!='twist' else m0[cols]==m1[cols]
