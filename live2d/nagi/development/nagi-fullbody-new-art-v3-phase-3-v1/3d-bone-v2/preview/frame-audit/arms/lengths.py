"""Audit the 3D input and the two motion exports in shoulder-relative coordinates."""
from pathlib import Path
import numpy as np,json,csv
d=Path(__file__).resolve().parent
r=d.parents[2]
base=r.parent/'psd-arm-fold/preview/frame-audit/arms/ray-fit'
def read(file):
 with (base/file).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(file,rows):
 with (d/file).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def get(p):
 m=json.loads((p/'runtime/motions/Sequence.motion3.json').read_text())
 return {k['Id'][5:]:np.asarray(k['Segments'][1::3]) for k in m['Curves']}
one,two=get(r.parent/'3d-bone-v1'),get(r)
assert all(np.array_equal(x,two[k]) for k,x in one.items() if 'Bow' in k or 'Waist' in k or 'Curl' in k or 'Fan' in k)
data=read('motion.csv')
xyz=np.array([row[6:9] for row in data],float).reshape(567,2,5,3)
joints=read('segments.csv')
fingers=read('fingers.csv')
links=np.array([row[7:10] for row in joints],float).reshape(567,2,14,3)
roots=np.array([row[5:8] for row in fingers],float).reshape(567,2,5,3)
lengths=[]
for n,(lo,hi) in enumerate(zip([0,2,5,8,11],[2,5,8,11,14])):
 parts=np.concatenate((roots[:,:,n:n+1],links[:,:,lo:hi]),2)
 lengths.append(np.linalg.norm(np.diff(parts,axis=2),axis=3))
actual=np.concatenate(lengths,2)
expected=np.array([row[6] for row in joints],float).reshape(567,2,14)
assert np.allclose(actual,expected,atol=.00003,rtol=0)
assert np.array_equal(expected,np.broadcast_to(expected[0,0],expected.shape))
assert np.allclose(actual[:,:,5:8].sum(2),40.2172,atol=.00003,rtol=0)
rows=[['F','動作','動作秒','本人側','上腕3D','前腕3D','掌3D','中指節長合計','上腕投影','前腕投影','上腕傾斜','前腕傾斜','掌傾斜']+[k+z for k in ['v1','v2'] for z in ['肘差','手首差','上腕角度差','前腕角度差','上腕長差','前腕長差']]]
for s,side in enumerate('RL'):
 v=np.diff(xyz[:,s],axis=1)
 norm=np.linalg.norm(v[:,:3],axis=2)
 assert np.allclose(norm,[125.5435,134.3933,39.9495],atol=.00003,rtol=0)
 goal=v[:,:,0]+1j*v[:,:,1]
 attrs=[*norm.T,actual[:,s,5:8].sum(1),abs(goal[:,0]),abs(goal[:,1]),*np.degrees(np.arcsin(v[:,:3,2]/norm)).T]
 for t in (one,two):
    def g(k):return t.get(k+side,0)
    a=np.exp(1j*np.radians(g('Arm')))
    b=np.exp(1j*np.radians(g('Elbow')))
    u=(19*(s*2-1)+123j)*a*(1-.4*abs(g('Upper'))+.024*g('HumerusFit'))
    f=(25*(s*2-1)+130j)*a*b*(1-.78*abs(g('Depth'))+.024*g('RadiusFit'))
    x,y=goal[:,0],goal[:,1]
    attrs.extend([abs(x-u),abs(x+y-u-f),abs(np.angle(u/x,deg=True)),abs(np.angle(f/y,deg=True)),abs(abs(x)-abs(u)),abs(abs(y)-abs(f))])
 for i in range(567):rows.append(data[10*i+5*s][:4]+[round(float(a[i]),6) for a in attrs])
write('projection.csv',[rows[0]]+sorted(rows[1:],key=lambda a:int(a[0])))
print('mean',np.array([r[13:] for r in rows[1:]]).mean(0).round(3))
