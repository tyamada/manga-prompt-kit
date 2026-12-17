import numpy as np,sys,json,hashlib,cv2 as cv
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
sz=int.from_bytes(b[12:16],'little')
g=json.loads(b[20:20+sz])
buf=memoryview(b)[28+sz:]
def blob(i):
 v=g['bufferViews'][i];s=v.get('byteOffset',0);return buf[s:s+v['byteLength']]
def get(i):
 a=g['accessors'][i];return np.frombuffer(blob(a['bufferView']),dtype={5126:'f4',5123:'u2',5125:'u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)

import subprocess,csv
here=Path(__file__).resolve().parent
root=here.parents[1]
tmp=Path(sys.argv[2]).resolve()
assert hashlib.sha256(b).hexdigest()=='adfd242317aaabc773f31f7fff7b013979fbb5baa47e97427a78913d9cb4e979'
assert g['extensions']['VRM']['meta']['licenseName']=='CC0'
def pos(i):
 parent=next((j for j,node in enumerate(g['nodes']) if i in node.get('children',[])),None)
 return np.array(g['nodes'][i]['translation'])+(pos(parent) if parent!=None else 0)
pivot=pos(20)
m=json.loads((root/'runtime/motions/TurnCheck.motion3.json').read_text(encoding='utf8'))
curve=next(c['Segments'] for c in m['Curves'] if c['Id']=='ParamAngleX')
assert np.allclose(curve[::3],np.arange(97)/30)
angles=np.array(curve[1::3])
parts=[]
for mesh in g['meshes']:
 for r in mesh['primitives']:
  mat=r['material'];attr=r['attributes']
  ix=get(r['indices']).reshape(-1,3)
  v=get(attr['POSITION'])
  ix=ix[v[ix,1].max(1)>1.27]
  if not len(ix):continue
  if mat==5:
   eyes=v[np.unique(ix)]
   centers=np.array([((p.min(0)+p.max(0))/2) for p in (eyes[eyes[:,0]>0],eyes[eyes[:,0]<0])])
  if mat==7 and len(np.unique(ix))>500:
   skin=v[np.unique(ix)]
   nose=skin[skin[:,2].argmin()]
   chin=skin[skin[:,1].argmin()]
  parts.append((mat,np.concatenate([v[ix],get(attr['TEXCOORD_0'])[ix],get(attr['NORMAL'])[ix]],axis=2)))
pts=np.vstack([centers,nose,chin])
scale=86/(centers[0,0]-centers[1,0])
def rotate(p,t):
 c,s=np.cos(np.radians(t)),np.sin(np.radians(t))
 return (p-pivot)@np.array([[c,0,-s],[0,1,0],[s,0,c]])+pivot
def project(p):
 return (p[...,:2]-centers.mean(0)[:2])*(-scale)+[200,181]
print(pivot,pts,scale,angles.min(),angles.max(),flush=True)
parts=[(m,np.concatenate([v for k,v in parts if k==m])) for m in sorted(set(k for k,v in parts))]
R=scale*(pivot[2]-nose[2])
fit=angles*np.where(angles<0,np.degrees(np.arcsin(74/R))/-angles.min(),np.degrees(np.arcsin(77/R))/angles.max())
print(fit.min(),fit.max(),flush=True)
ns=range(194)
allangles=np.r_[angles,fit]
np.save(tmp/'projected.npy',np.array([project(rotate(pts,t)) for t in allangles]))
np.save(tmp/'angles.npy',allangles)
proc=subprocess.Popen(['java','-cp',str(tmp),'Draw',str(len(ns))],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def send(*ints):proc.stdin.write(np.array(ints,dtype='>i4').tobytes())
for m in g['materials']:
 p=m['pbrMetallicRoughness'];im=g['images'][g['textures'][p['baseColorTexture']['index']]['source']]
 a=cv.imdecode(np.frombuffer(blob(im['bufferView']),np.uint8),-1)
 if a.shape[2]==3:a=cv.cvtColor(a,cv.COLOR_BGR2BGRA)
 a[:,:,:3]=(a[:,:,:3]*np.power(p['baseColorFactor'][:3][::-1],1/2.2)).astype('uint8')
 if m.get('alphaMode')=='OPAQUE':a[:,:,3]=255
 send(a.shape[1],a.size);proc.stdin.write(a.tobytes())
for n in ns:
 t=allangles[n]
 for m,a in parts:
  p=a[:,:,:3];q=rotate(p,t)
  if m in (9,10,11):q=p+(q-p)*np.clip((p[:,:,1:2]-1.335)/.072,0,1)
  lum=.83+.18*np.clip(a[:,:,5:]@np.array([.35,.5,-.85]),0,1)
  send(m,len(p));proc.stdin.write(np.dstack([project(q)*3,q[:,:,2],a[:,:,3:5],lum]).astype('>f4').tobytes())
 send(-1);proc.stdin.flush()
 im=np.frombuffer(proc.stdout.read(1080*1200*3),np.uint8).reshape(1080,1200,3)
 cv.imwrite(str(tmp/f'{n}.png'),cv.resize(im,(400,360),interpolation=cv.INTER_AREA))
proc.stdin.close()
assert proc.wait()==0
