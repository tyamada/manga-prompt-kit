from pathlib import Path
import sys,json
d=Path(sys.argv[3]).resolve()
__file__=str(d/'compare.py')
t=Path(__file__).read_text(encoding='utf8')
exec(t[:t.index('def write(')])
sys.path.insert(0,str(d.parents[2]/'source'))
from render import render
cs=json.loads((d.parents[2]/'runtime/motions/Sequence.motion3.json').read_text())['Curves']
keys=[c['Id'][5:] for c in cs]
a=np.array([c['Segments'][1::3] for c in cs]).T
cap=cv.VideoCapture(str(d.parents[3]/'psd-focus/preview/psd.mp4'))
def plot(row):
 for name in ['UpperR','DepthR','HandPitchR','HandRollR','ForeTwistR','CuffOpenR']: print(name,row[keys.index(name)])
plot(a[130])
old=cv.VideoCapture(str(d.parents[3]/'psd-arm-curve/preview/psd.mp4'))
for v in (old,cap):v.set(cv.CAP_PROP_POS_FRAMES,130)
oldgray=cv.cvtColor(cap.read()[1][80:,:640],cv.COLOR_BGR2GRAY)
prev=old.read()[1][80:,:640]
pics=render(keys,a[[130,0]])[:,:,:,::-1]
ref=cv.imread(str(d.parents[3]/'psd-arm-curve/preview/rest.png'))
assert np.array_equal(pics[1],ref)
imgs=[norm(p,phase(130)) for l,p in refs[130]]+[prev,pics[0].copy()]
for j,im in enumerate(imgs):
 newgray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 ar=measure(130,im,int(j>1),0,0)
 print(j,[p[0].round(1).tolist() for p in ar])
cv.imwrite(str(d/'pilot.png'),cv.resize(np.hstack([im[221:428,105:285] for im in imgs]),None,fx=2,fy=2))
