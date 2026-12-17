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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v193','tracking-v194').replace('追従 v193','追従 v194')
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
# Use both ends of each visible yaw interval. The two passes through the
# same plate have different fractional yaw, especially at F44 and F95.
# Separate F45 from F2 on the same yaw exposure, keeping the original gates.
marker='var keys=hold(yaw,List.copyOf(gate.keySet()));'
assert s.count(marker)==1
s=s.replace(marker,'if(i==59)gate.put(-1.195f,true);\n            '+marker)
key='forms.add(new BuildNagi.Form(gridPoints.clone(),layer.equals("Fringe")?197:119,'
assert s.count(key)==1
s=s.replace(key,'''float[] tuned=gridPoints.clone();
                        if(visible && frame<2){
                            boolean low=k==2;
                            float inward=switch(i){
                                case 57 -> low?-4.3f:8.4f;
                                case 58 -> 0f;
                                case 59 -> k==4?-1.0f:5.7f;
                                case 61,62,63,65,66 -> 4.45f;
                                case 67 -> 3.6f;
                                case 69 -> 0f;
                                default -> 0f;
                            };
                            for(int j=0;j<tuned.length;j+=2){
                                int c=j/2%(cols+1);
                                float h0=j/2/(cols+1)*8f/meshRows;
                                float dx=0;
                                if(Math.min(c,9-c)<=2){
                                    dx=(c<5?1:-1)*inward*(h0==5?1f:h0==6?.77f:h0==7?.14f:0f);
                                }
                                if(i==68 && low && (c==4||c==5)){
                                    if(h0==3||h0==4)dx=-4.35f;
                                    if(h0==2)dx=-1.8f;
                                }
                                tuned[j]+=dx/(1.875f*BuildNagi.WIDTH);
                            }
                        }
                        forms.add(new BuildNagi.Form(tuned,layer.equals("Fringe")?197:119,''')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
cv.setNumThreads(2)
def sat(z):return np.clip(z,0,1)
def blur(z,r):return cv.GaussianBlur(z,(0,0),r)
for layer in ('Head','Fringe'):
 files=[f'Turn{layer}{i:03}.png' for i in range(129)]
 tex=np.stack([cv.imread(str(base/f),-1) for f in files])
 gray=np.stack([cv.cvtColor(t,cv.COLOR_BGRA2GRAY) for t in tex]).astype('float32')
 y,x=np.indices(gray.shape[1:],dtype='float32')
 X=94+2*x;Y=78+2*y
 masks=(tex[...,3]>235)&(gray<136)&(tex[...,0].astype(float)-tex[...,2]>10)
 # Thin ridges from the resting central part. Sample only line contrast.
 ink=np.clip(blur(gray[64],1.55)-gray[64],0,25)*masks[64]
 for i,file in enumerate(files):
  if i==64:continue
  d=i-64;src=gray[i]
  u=X-322-d
  top=sat((Y-124)/12)*sat((248-Y)/24)
  side=sat((abs(u)-55)/26)*sat((Y-286)/18)*sat((377-Y)/30)
  rear=sat((abs(X-320)-83)/23)*sat((Y-348)/30)*sat((423-Y)/24)
  rest=sat((12-abs(d))/8)
  # Stabilize the dark/light boundary around the ear without sampling skin.
  strength=max(np.exp(-.5*((i-104)/8)**2),np.exp(-.5*((i-24)/8)**2))
  num=np.zeros_like(src);den=num.copy()
  for j in range(max(0,i-12),min(129,i+13)):
   if j==64:continue
   dx=(j-i)*(.48*side+.12*rear)
   def sample(z):return cv.remap(z,x+dx,y,cv.INTER_LINEAR)
   wgt=np.exp(-.5*((j-i)/5.6)**2)*sample(masks[j].astype('float32'))
   num+=wgt*sample(gray[j]);den+=wgt
  avg=num/np.maximum(.001,den)
  # Reintroduce parallel narrow highlights on the outer rear masses.
  ridge=src-blur(src,2.15)
  thin=cv.remap(ink,x-d*.48,y,cv.INTER_LINEAR)*sat((103-abs(u))/34)
  fine=np.clip(ridge*.27,-5,4)-sat((73-src)/14)*2.0
  delta=top*(fine-thin*(.42+.46*rest))
  delta+=side*strength*(.91*(avg-src)+.27*(blur(avg,1.12)-avg))
  delta+=rear*(np.clip(ridge*.58,-5,6)+sat((src-76)/15)*5)
  for sign in [-1,1]:
   t=sign*(X-320)
   for radius,k in [(114,0),(132,1)]:
    track=radius+.215*(Y-375)+.11*d*sign
    line=np.exp(-.5*((t-track)/1.65)**2)
    delta+=line*rear*(24-4*k)*sat((src-48)/24)
  # Carry the same shaded mass through the disappearing far-ear gap.
  # Only hair-coloured texels participate. Do not copy skin or change alpha.
  far=sat((X-376)/17)*sat((Y-280)/13)*sat((370-Y)/24)*sat((i-90)/10)*sat((123-i)/11)
  if far.max()>0:
   den2=np.zeros_like(src);num2=np.zeros_like(src)
   for j in range(90,124):
    xx=x+(j-i)*.18
    w2=cv.remap(masks[j].astype('float32'),xx,y,cv.INTER_LINEAR)*np.exp(-.5*((i-j)/6.2)**2)
    den2+=w2
    num2+=w2*cv.remap(gray[j],xx,y,cv.INTER_LINEAR)
   field=num2/np.maximum(den2,.001)
   delta+=far*.95*(field-src-delta)
   # Keep the thin shadow band centered on the turning far temple.
   axis=X-.28*(i-104)+.10*(Y-310)
   dark=sat((axis-386)/13)*sat((428-axis)/12)
   mass=sat((axis-416)/12)*sat((450-axis)/12)
   light=sat((src-43)/9)*sat((103-src)/20)
   delta+=far*light*(dark*(49-src-delta)*.82+mass*(73-src-delta)*.72)
  delta=np.rint(masks[i]*np.clip(delta,-24,26)).astype('int16')
  mat=tex[i].copy()
  mat[:,:,:3]=np.clip(mat[:,:,:3].astype('int16')+delta[:,:,None],0,255)
  assert cv.imwrite(str(work/file),mat)
