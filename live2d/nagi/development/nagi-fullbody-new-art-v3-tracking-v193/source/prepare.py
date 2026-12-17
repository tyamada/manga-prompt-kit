import sys,shutil
from pathlib import Path
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
for pattern in ('TurnArt','MouthArt','BlinkArt','Detail'):
    for f in base.glob(pattern+'*.png'):shutil.copy2(f,work/f.name)
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v192','tracking-v193').replace('追従 v192','追従 v193')
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
import ast
# Drive both surfaces to full coverage before the first sampled turn frame.
for side in range(2):
 for kind in ['Cloth','Lock']:
  start=s.index(f'String label="Turn{kind}{side}"')
  end=s.index('BuildNagi.setKeys(layer',start)
  block=s[start:end]
  times=([0,3,93,96] if kind=='Cloth' else list(range(0,97,3)))
  orig=','.join(map(str,times))
  block=block.replace('turnClock,'+orig+')','turnClock,0,1,'+','.join(map(str,times[1:-1]))+',95,96)')
  block=block.replace('var keyed=new ArrayList<BuildNagi.Form>();','''float[][] extended=new float[offsets.length+2][3];
            System.arraycopy(offsets,1,extended,2,offsets.length-2);
            for(int c=0;c<3;c++){
                extended[1][c]=offsets[1][c]/3;
                extended[extended.length-2][c]=offsets[offsets.length-2][c]/3;
            }
            offsets=extended;
            var keyed=new ArrayList<BuildNagi.Form>();''')
  s=s[:start]+block+s[end:]
# Rear hair only. Avoid the large reversal at the two nearest nonzero yaw keys.
i0=s.index('float[][] hairGuide=')+len('float[][] hairGuide=')
end=s.index(';',i0)
guide=np.array(ast.literal_eval(s[i0:end].replace('{','[').replace('}',']').replace('f','')))
for i,val in {61:7.4,62:7.8,63:8.3,65:8.2,66:8.4,67:9.2}.items():
 guide[i,[0,1,4,5]]=[val,val*.77,-val,-val*.84]
s=s[:i0]+'{'+','.join('{'+','.join('%.4ff'%v for v in row)+'}' for row in guide)+'}'+s[end:]
# Match the tapered tips in the reference. Keep the short strands rooted.
assert s.count('7.8f*(1-f*f)')==2
s=s.replace('7.8f*(1-f*f)+.26f','6.8f*(1-f*f)+.15f').replace('(-5+14*f+11*f*f)','(-5+12*f+9*f*f)').replace('t)*.43f','t)*.30f')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
# Bake an angle-continuous luminance field into the two hair materials.
# Never interpolate facial features or alpha. The shared rest material stays unchanged.
cv.setNumThreads(2)
def ramp(z):return np.clip(z,0.,1.)
for layer in ['Head','Fringe']:
 files=[f'Turn{layer}{i:03}.png' for i in range(129)]
 tex=np.stack([cv.imread(str(base/name),-1) for name in files])
 lum=np.stack([cv.cvtColor(t,cv.COLOR_BGRA2GRAY) for t in tex]).astype('float32')
 y,x=np.indices(lum.shape[1:],dtype='float32')
 Y=78+2*y;X=94+2*x
 masks=(tex[...,3]>245)&(lum<126)&(tex[...,0].astype(float)-tex[...,2]>11)
 for i,name in enumerate(files):
  if i==64:continue
  a=(i-64)/4
  middle=320+4*a
  temple=ramp((abs(X-middle)-59)/21)*ramp((Y-285)/21)*ramp((392-Y)/31)
  top=ramp((Y-125)/18)*ramp((251-Y)/28)
  zone=np.maximum(temple,top)
  # Exclude the jaw, eyes, ear skin and nose, including bilinear sampling margins.
  active=zone*masks[i]*ramp((131-lum[i])/13)
  src=lum[i]
  num=np.zeros_like(src);den=num.copy()
  for j in range(max(0,i-10),min(129,i+11)):
   if j==64:continue
   shift=(j-i)*(.88*top+.74*temple)
   def sample(img):return cv.remap(img,x+shift,y,cv.INTER_LINEAR)
   weight=np.exp(-.5*((i-j)/4.7)**2)*sample(masks[j].astype('float32'))
   num+=sample(lum[j])*weight;den+=weight
  avg=num/np.maximum(.001,den)
  target=src+(.83*top+.93*temple)*(avg-src)
  detail=target-cv.GaussianBlur(target,(0,0),1.22)
  delta=target-src+np.clip(detail*(.69-.37*temple),-8,6)*ramp((123-src)/20)
  delta-=ramp((73-target)/14)*5.8*top
  # Glint coverage correction in the broad left band. Calibrate from original
  # time marks on both passes, taper out before the middle of the fringe.
  exposure=np.interp(i,[88,94,97,99,100,102,103,105,107,109,110,113,116,120,124],
                       [0,3,4.4,4,3.7,1.0,-1.2,-4.0,-5.6,-6,-6,-4,-2,-1,0])
  band=ramp((Y-140)/16)*ramp((222-Y)/15)*ramp((338-X)/30)
  delta+=exposure*band*ramp((target-73)/10)*ramp((122-target)/15)
  # Keep local ink definition on the darker side of the internal lines.
  high=src-cv.GaussianBlur(src,(0,0),1.5)
  delta+=np.clip(high*.24,-3,2)*ramp((116-src)/18)*top*ramp((abs(i-64)-12)/8)
  # Suppress the abrupt dark edge along the outer temple on the return.
  side=temple*ramp((X-390)/23)*ramp((i-94)/7)*ramp((118-i)/7)
  delta+=side*(cv.GaussianBlur(target,(0,0),1.05)-target)*.48
  delta*=ramp((abs(i-64)-4)/5)
  delta=np.rint(active*np.clip(delta,-19,19)).astype('int16')
  mat=tex[i].copy()
  mat[:,:,:3]=np.clip(mat[:,:,:3].astype('int16')+delta[:,:,None],0,255)
  assert cv.imwrite(str(work/name),mat)
