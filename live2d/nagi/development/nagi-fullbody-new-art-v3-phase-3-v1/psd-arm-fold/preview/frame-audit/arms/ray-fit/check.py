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
for b in [read('../curl-fit/fingers'),a]:
 print(np.mean([float(w[-2])for w in b if w[-2]]),[max((float(w[k]),w[0]) for w in b if w[4]=='親指' and int(w[0])<=96)for k in [12,13,14]])
for i in np.where(np.roll([w[1]for w in out[1:]],1)!=np.array([w[1]for w in out[1:]]))[0]:assert vel[i]==0

for m in dict.fromkeys(row[1]for row in out[1:]):
 rr=[row for row in out[1:]if row[1]==m]
 print(m, np.round(np.array([row[6:]for row in rr]).max(0),2))

assert np.max(abs(np.array([w[5:11] for w in read('../curl-fit/fingers') if w[1]=='待機'],float)-np.array([w[5:11] for w in a if w[1]=='待機'],float)))<.00002
print('thumb change',max(abs(rad-rad[0]).ravel()))

scaleSource=read('../digits/motion')
old=read('../curl-fit/motion')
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
baseline=read('../curl-fit/segments')
for a0,a1 in zip(baseline,j):
 if a1[1]=='待機':
  assert a0[7:10]==a1[7:10]
for a0,a1 in zip(read('../curl-fit/finger-roll'),ro):
 if a1[1]=='待機':assert float(a1[8])==float(a0[8])==0.

# Previous vs new motion over exactly the same 30 Hz windows.
comp=[['動作','開始F','終了F','版','右親指最大移動','右親指最大二階差分','右親指二階差分RMS','上腕最大ひねり差','前腕最大ひねり差','指節最大方向差','指節最大面方向差']]
for lo,hi in [(49,56),(71,77),(15,96),(113,130),(148,188),(105,189),(198,278),(287,389),(398,494),(504,566)]:
 for folder,tag in [('../curl-fit/','前'),('','後')]:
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
oldTips=read('../curl-fit/fingers')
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
 prior=read('../curl-fit/'+name)
 current=read(name)
 for m0,m1 in zip(prior,current):
  if m0[1]=='待機':
   cols={'motion':slice(6,9),'segments':slice(7,10),'fingers':slice(5,11),'twist':slice(7,11),'finger-roll':slice(10,13)}[name]
   assert np.allclose(np.array(m0[cols],float),np.array(m1[cols],float),atol=.00002,equal_nan=True) if name!='twist' else m0[cols]==m1[cols]

# Expose both neighbouring drawings, including frames without a direct reference.
# The interpolated XY track is a diagnostic, never a measured target.
from collections import defaultdict
samples=defaultdict(list)
for row in arts:
 if row[7] and row[8]:
  samples[(int(row[0]),row[3],row[6])].append(np.array(row[7:9],float))
points={k:np.mean(vals,axis=0) for k,vals in samples.items()}
adj=[['F','動作','秒','側','部位','種別','前原画F','後原画F','比較X','比較Y','前版位置差','今回位置差','今回X','今回Y','今回Z','直前からの移動','直後への移動']]
r=read('motion')
for b0,b1 in zip(read('../curl-fit/motion'),r):
 i=int(b1[0])
 m=b1[1]
 key=b1[3],b1[5]
 xy=np.array(b1[6:8],float)
 def search(sign):
  for k in range(5):
   f=i+k*sign
   if not (0<=f<567) or r[10*f][1]!=m:break
   if (f,*key) in points:return f
  return None
 left,right=search(-1),search(1)
 ref=None
 kind='待機' if m=='待機' else '参照不足'
 if left is not None and right is not None and right-left<=4 and m!='待機':
  if left==right:
   kind='原画'
   ref=points[i,*key]
  else:
   kind='原画間の線形推定'
   ref=((right-i)*points[left,*key]+(i-left)*points[right,*key])/(right-left)
 vals=['']*4 if ref is None else np.round([*ref,np.linalg.norm(np.array(b0[6:8],float)-ref),np.linalg.norm(xy-ref)],5).tolist()
 adj.append(b1[:4]+[b1[5],kind,left,right,*vals,*b1[6:10],r[(len(adj)-1+10)%len(r)][9]])
assert len(adj)==5671
with (p/'brackets.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(adj)
for kind in ('原画','原画間の線形推定','参照不足','待機'):
 sub=[z for z in adj if z[5]==kind]
 print(kind,len(sub),np.mean(np.array([z[10:12]for z in sub],float),axis=0) if sub and sub[0][10]!='' else '')

# Summarise direct comparison coverage without treating interpolated data as measurements.
coverage=[['動作','動作コマ','原画時点','直接照合点','補間推定点','参照不足点','原画点差前','原画点差後','前後傾斜比較可能数','傾斜絶対値差前','傾斜絶対値差後']]
for title in dict.fromkeys(w[1] for w in r if w[1]!='待機'):
 sample=[w for w in adj if w[1]==title]
 direct=[w for w in sample if w[5]=='原画']
 estimated=sum(w[5]=='原画間の線形推定' for w in sample)
 tilts=[[float(w[10]) for w in read(src+'tilt-art') if w[1]==title and w[10]] for src in ['../curl-fit/','']]
 assert len(tilts[0])==len(tilts[1])
 coverage.append([title,len(sample)//10,len(set(w[0]for w in direct)),len(direct),estimated,len(sample)-len(direct)-estimated,*np.round(np.mean(np.array([w[10:12] for w in direct],float),axis=0),5),len(tilts[0]),*[round(float(np.mean(v)),5) if v else '' for v in tilts]])
with (p/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(coverage)

# Test the hypothesis that the drawn views are orthographic observations of one pose.
# All lengths in frontal reference pixels. A yaw rotation preserves vertical length.
depth=[['側','正面肘の参照','仮定角','正面前腕X','正面前腕Y','斜め前腕X','斜め前腕Y','正面と骨長からの絶対Z差','両図の横位置からの符号付きZ差','推定骨格のZ差','小さい方の横位置残差','縦位置残差']]
for k,side in enumerate('RL'):
 ob=[w for w in read('oblique') if w[0]==side]
 scale=(float(scaleSource[2400+5*k+1][7])-float(scaleSource[2400+5*k][7]))/163
 ux,uy=(np.array(ob[1][2:4],float)-np.array(ob[0][2:4],float))*scale
 jointrow=next(w for w in read('bow-center') if w[0]=='240' and w[3]==side)
 wrist=points[240,side,'手首']
 dz=float(ob[1][-1])-float(ob[0][-1])
 for name,cols in [('袖目印',5),('肘中心推定',7)]:
  dx,dy=wrist-np.array(jointrow[cols:cols+2],float)
  z=np.sqrt(134.3933**2-dx**2-dy**2)
  for yaw in (30,45,60):
   v=np.radians(yaw)*(1-2*k)
   target=(ux-dx*np.cos(v))/np.sin(v)
   error=min(abs(dx*np.cos(v)+zz*np.sin(v)-ux) for zz in (z,-z))
   depth.append([side,name,yaw,*np.round([dx,dy,ux,uy,z,target,dz,error,abs(uy-dy)],4)])
with (p/'depth.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(depth)

for oldPt,newPt in zip(read('../curl-fit/motion'),r):
 if 198<=int(newPt[0])<=278 and newPt[5] in ['肩','肘','手首']:
  assert newPt[6:9]==oldPt[6:9]
for group in (['手を振る'],['説明'],['お礼']):
 for name in ('親指','人差し指','中指','薬指','小指'):
  pts=[w for w in read('digit-check') if w[1] in group and w[4]==name and w[-1]]
  if pts:print(group[0],name,len(pts),np.mean(np.array([w[-2:] for w in pts],float),0))

# Adjacent angular changes are computed from the exported segment axes.
segA=read('../curl-fit/segments')
segB=read('segments')
assert len(segA)==len(segB)==15876
peakRows=[['F','動作','秒','側','指','節','方向差前','方向差後','動作内最大前','動作内最大後']]
for name in dict.fromkeys(w[1] for w in segB if w[1]!='待機'):
 for side in 'RL':
  for digit in dict.fromkeys(w[4] for w in segB[:14]):
   ids=[k for k,w in enumerate(segB) if w[1]==name and w[3]==side and w[4]==digit]
   a0=max(ids,key=lambda k:float(segA[k][12]))
   a1=max(ids,key=lambda k:float(segB[k][12]))
   for ix in sorted(set([a0,a1])):
    peakRows.append(segB[ix][:6]+[segA[ix][12],segB[ix][12],segA[a0][12],segB[a1][12]])
with (p/'rotation-peaks.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(peakRows)
# Wrist, MCP and fingertip from the actual serialized chain.
reachRows=[['F','動作','秒','側','版','掌の長さ','中指節長合計','手首から中指先の直線距離','同正面投影','絵の手首から指先代表点','MCP屈曲','PIP屈曲','DIP屈曲']]
for src,tag in [('../curl-fit/','前'),('','後')]:
 coords0=np.array([w[6:9] for w in read(src+'motion')],float).reshape(567,2,5,3)
 srows=read(src+'segments')
 for f in range(567):
  for k,side in enumerate('RL'):
   arm=coords0[f,k]
   segs=srows[28*f+k*14+5:28*f+k*14+8]
   assert all(w[4]=='中指' for w in segs)
   palm=np.linalg.norm(arm[3]-arm[2])
   phal=sum(float(w[6]) for w in segs)
   assert abs(palm-39.9495)<.0001 and abs(phal-40.2172)<.0001
   end=arm[4]-arm[2]
   ref=''
   if (f,side,'指先代表点') in points and (f,side,'手首') in points:ref=round(float(np.linalg.norm(points[f,side,'指先代表点']-points[f,side,'手首'])),5)
   reachRows.append(segs[0][:4]+[tag,*np.round([palm,phal,np.linalg.norm(end),np.linalg.norm(end[:2])],5),ref,*[w[10] for w in segs]])
with (p/'reach.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(reachRows)
