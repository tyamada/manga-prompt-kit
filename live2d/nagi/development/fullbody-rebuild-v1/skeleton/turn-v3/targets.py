# id, camera, sheet, crop, factor, axis, crown, hem/sole, R eye, L eye, chin
marks=[
('N0192',45,0,0,1007,1007/640,324,54,954,(352,146),None,(361,195)),
('N0192',-90,1,0,887,887/640,170,21,1246,(135,153),(177,142),(161,216)),
('N0191',90,4,0,887,887/640,362,21,1168,(365,145),(401,144),(386,213)),
('N0156',90,2,856,1290,1,1142,47,709,(1149,250),(1216,249),(1189,357)),
('N0159',90,2,426,856,1,704,47,709,(733,250),(783,249),(758,357)),
('N0146',90,2,1290,1774,1,1583,47,709,(1614,250),(1660,249),(1640,357)),
('N0171',-45,5,0,724,2172/640,104,11,185,(99,61),(121,61),(111,89)),
('N0173',-45,5,724,1448,2172/640,317,11,185,(311,61),(334,61),(321,89)),
('N0174',-45,5,1448,2172,2172/640,531,11,185,(520,61),(543,61),(531,89))]
# Independent body axis estimate. Each entry gives observed joint center in 640-wide sheet.
body={
 ('N0192',45):dict(zip('neck waist shoulder.R shoulder.L elbow.R elbow.L wrist.R wrist.L ankle.R ankle.L'.split(),[(323,221),(321,379),(260,266),(354,266),(251,380),(382,380),(238,509),(406,509),(289,890),(340,890)])),
 ('N0192',-90):dict(zip('neck waist shoulder.L elbow.L wrist.L ankle.L'.split(),[(200,244),(168,446),(230,304),(230,454),(232,623),(195,1158)])),
 ('N0191',90):dict(zip('neck waist shoulder.R elbow.R wrist.R ankle.R'.split(),[(339,230),(365,428),(324,292),(335,431),(332,590),(348,1086)]))}
import csv
from pathlib import Path
with (Path(__file__).parent/'../turn-v2/projection.csv').open(encoding='utf-8-sig') as h:
 axes={(r['id'],int(r['angle']),r['joint']):float(r['x']) for r in csv.DictReader(h) if (r['id'],int(r['angle'])) in body}
revised={}
for i,a,s,l,r,m,x,t,b,u,v,z in marks:
 scale=m*(b-t)/(930 if s in (0,1,4) else 339)
 torso=body.get((i,a),{})
 if torso:x=sum(p[0]-axes[i,a,k]*scale/m for k,p in torso.items())/len(torso)
 obs={k:((p[0]-x)*m/scale,(p[1]-t)*m/scale) for k,p in zip(('eye.R','eye.L','chin'),(u,v,z)) if p}
 for k,p in torso.items():obs[k]=((p[0]-x)*m/scale,(p[1]-t)*m/scale)
 revised[i,a]=(x*m-l,t*m,scale,obs)
if __name__=='__main__':
 import csv
 with open('cuts.csv','w',newline='') as h:
  w=csv.writer(h,lineterminator=chr(10));w.writerow(['id','angle','sheet','left','right']);w.writerows([r[:5] for r in marks])
