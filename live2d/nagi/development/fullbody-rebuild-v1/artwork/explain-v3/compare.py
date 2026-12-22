import csv,json,math,statistics as st
from pathlib import Path
D=Path(__file__).resolve().parent
def rows(p):
 return list(csv.DictReader((D/p).open(encoding='utf-8-sig')))
def arm(p):
 out={}
 for r in rows(p+'arm.csv'):
  out.setdefault(r['id'],{})[r['joint']]=[float(r[k]) for k in ('right930','down930','forward930')]
 return out
before=arm('../explain-v2/')
after=arm('')
def project(v,ang):
 x,y,z=v;t=math.radians(ang)
 return (-x*math.cos(t)+z*math.sin(t),y)
def score(p,a):
 tips=[project(p[k+'Tip'],a) for k in ['index','middle','ring','little']]
 return [math.dist(x,y) for x,y in zip(tips,tips[1:])]
records=[]
for r in rows('audit.csv'):
 k=r['id']
 if k in ['N0275','N0278']:continue
 for angle in [90,45,0,-45,-90]:
  for pair,x,y in zip(['index-middle','middle-ring','ring-little'],score(before[k],angle),score(after[k],angle)):
   records.append([k,r['frame'],angle,pair,round(x,3),round(y,3)])
with (D/'digits.csv').open('w',encoding='utf-8',newline='') as f:
 csv.writer(f,lineterminator='\n').writerows([['id','frame','angle','pair','v2','v3']]+records)
for a in [[90,45,-45,-90],[0]]:
 d=[r for r in records if r[2] in a]
 print(a,len(d),[(sum(r[i]<7.5 for r in d),sum(max(0,7.5-r[i])**2 for r in d)) for i in (4,5)])
for file,keys in [('anchors.csv','headV2 headV3 legsV2 legsV3 skirtV2 skirtV3'),('audit.csv','elbowFit wristFit middleFit colorMatchedPoints occludedArmPoints')]:
 d=[r for r in rows(file) if r['id'] not in ['N0275','N0278']]
 for k in keys.split():
  v=[float(r[k]) for r in d]
  print(k,round(st.mean(v),4),max(v),round(sum(v),3))
for old,new in zip(rows('../explain-v2/audit.csv'),rows('audit.csv')):
 assert old['id']==new['id']
 for k in ['elbowFit','middleFit','wristFit','maxTop930','maxFloor930']:
  assert float(old[k])>=float(new[k]),(old['id'],k)
