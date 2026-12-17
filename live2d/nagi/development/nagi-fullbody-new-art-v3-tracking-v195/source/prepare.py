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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v194','tracking-v195').replace('追従 v194','追従 v195')
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
import csv
audit=dev/'nagi-fullbody-new-art-v3-tracking-v194/preview'
def read(path):
 with (audit/path).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def numbers(rows,k):return np.array([float(r[k] or 'nan') for r in rows])
def smooth(z,sigma):
 d=np.arange(len(z))
 w=np.exp(-.5*((d[:,None]-d)/sigma)**2)
 return w@z/w.sum(1)
def arr(z):return '{'+','.join('%.3ff'%n for n in z)+'}'
timeline=read('hair-audit/frames.csv')
yaw=numbers(timeline,'顔向き入力')
idx=np.rint(64+4*yaw).astype(int)
# Limit bends to the intermediate angles. Keep both reversal poses fixed.
bend=np.interp(np.arange(129),[0,57,64,65,67,68,69,74,80,86,91,95,99,103,108,111,115,119,128],
 [0,0,0,1.4,4.1,0,4.1,3.5,1.3,0,-1,-2.5,-4.4,-4.3,-5.2,-5,-2.9,0,0])
marker='float[][] hairGuide='
s=s.replace(marker,'float[] fringeBend='+arr(bend)+';\n        '+marker)
key='tuned[j]+=dx/(1.875f*BuildNagi.WIDTH);'
assert s.count(key)==1
s=s.replace(key,'''if(h0==4||h0==3){
                                    float dist=Math.abs(94+c*51.33333f-(320+angle*4.05f));
                                    dx+=fringeBend[i]*fade((97-dist)/60)*(h0==4?1f:.26f);
                                }
                                '''+key)
measure=read('fringe-review/fringe.csv')
art=read('fringe-review/pairs.csv')
# The new tips attach at the last reliably separated pixels, not at the brow.
times=sorted(set([0,1,*range(2,96,2),95,96,15,33,61,63,81,83,85]))
for j,(name,rootY,span,end,lean,back) in enumerate([
 ('Brow',244,5.5,261,-6.0,3.0),('Inner',248,3.9,262.5,-2.7,0.5),('Outer',248,4.5,266.5,-5.0,3.6)],1):
 rows=measure[j::4]
 x=numbers(rows,'圧縮前先端X');ok=np.where(np.isfinite(x))[0]
 x=np.interp(np.arange(97),ok,x[ok])
 roots=smooth(x,.86)+back+.44*bend[idx]
 keyY={}
 for r in art:
  if r['F']==r['原画F'] and r['前髪']==rows[0]['前髪'] and r['原画先端Y']:
   keyY.setdefault(int(r['F']),float(r['原画先端Y']))
 y=smooth(np.interp(np.arange(97),list(keyY),list(keyY.values())),2.4)
 heights=end+np.clip((y+1-end)*.72,-2,2.2)
 code='''{
            String id="TurnFineNAME";
            var strip=new java.awt.image.BufferedImage(10,20,java.awt.image.BufferedImage.TYPE_INT_ARGB);
            for(int finey=0;finey<20;finey++)for(int finex=0;finex<10;finex++){
                int d=(int)(7*Math.sin(Math.PI*finex/9))-(finey*3/20);
                strip.setRGB(finex,finey,0xff403c58+0x10101*d);
            }
            ImageIO.write(strip,"png",new File(id+".png"));
            var part=mesh(id,id,310,129,10,20,3,1,BuildNagi.ROOT);
            var clock=withValues(turnClock,TIMES);
            float[] roots=ROOTS, ends=ENDS;
            var forms=new ArrayList<BuildNagi.Form>();
            for(int t=0;t<roots.length;t++){
                float[] pts=new float[16];
                for(int r=0;r<=3;r++){
                    float f=r/3f;
                    float cx=roots[t]+(LEANf)*f*(.76f+.24f*f);
                    float cy=ROOTY+f*(ends[t]-ROOTY);
                    float finewidth=SPANf*(1-f*.58f-f*f*.42f)+.58f;
                    for(int c=0;c<2;c++){
                        int k=4*r+2*c;
                        pts[k]=(280+cx+(c-.5f)*finewidth)/1.875f;
                        pts[k+1]=cy/1.875f;
                    }
                }
                float alpha=(t==0||t==roots.length-1)?0f:(t==1||t==roots.length-2)?.72f:1f;
                forms.add(new BuildNagi.Form(pts,199,alpha,BuildNagi.CANVAS,List.of(t)));
            }
            BuildNagi.setKeys(part,List.of(clock),forms);
        }
        '''
 for a,b in [('NAME',name),('TIMES',','.join(map(str,times))),('ROOTS',arr(roots[times])),('ENDS',arr(heights[times])),('LEAN',str(lean)),('ROOTY',str(rootY)),('SPAN',str(span))]:code=code.replace(a,b)
 marker='var progress=Class.forName'
 s=s.replace(marker,code+marker)
(work/'TrackingModel.java').write_text(s,encoding='utf8')
cv.setNumThreads(2)
def sat(z):return np.clip(z,0,1)
for layer in ('Head','Fringe'):
 for i in range(129):
  name=f'Turn{layer}{i:03}.png'
  a=cv.imread(str(base/name),-1)
  if i==64:
   shutil.copy2(base/name,work/name);continue
  y,x=np.indices(a.shape[:2],dtype='float32')
  Y=78+2*y;X=94+2*x;d=i-64
  gray=cv.cvtColor(a,cv.COLOR_BGRA2GRAY).astype('float32')
  m=(a[:,:,3]>238)&(gray<128)&(a[:,:,0].astype(float)-a[:,:,2]>11)
  # Tapered lines move continuously with yaw, including through the shine.
  t=sat((Y-125)/113)
  mid=321+d*.94
  top=sat((Y-125)/19)*sat((248-Y)/24)
  delta=np.zeros_like(gray)
  for shift,curve,k in [(-10,-44,19),(6,-7,15),(13,9,18),(-17,-79,15),(21,62,14)]:
   axis=mid+shift+curve*np.sqrt(t)+t*(1-t)*24
   delta-=k*top*np.exp(-.5*((X-axis)/1.23)**2)*sat((gray-42)/17)
  near=sat((Y-331)/31)*sat((427-Y)/27)*sat((abs(X-320)-85)/18)
  for sg in [-1,1]:
   for radius in [109,126,139]:
    axis=radius+(Y-373)*.197+.12*d*sg
    delta+=near*28*np.exp(-.5*((sg*(X-320)-axis)/1.4)**2)*sat((gray-48)/20)
  # Feather the temple's moving inner shadow at the two edges of its yaw range.
  far=sat((X-379)/19)*sat((Y-289)/14)*sat((365-Y)/26)
  u=X-.28*(i-104)+.1*(Y-310)
  shade=sat((u-386)/13)*sat((428-u)/12)
  weight=np.interp(i,[82,88,94,100,110,116,122,128],[0,.24,.52,.27,.30,.56,.32,0])
  delta+=far*weight*shade*(50-gray)*sat((gray-38)/11)*sat((96-gray)/20)
  a[:,:,:3]=np.clip(a[:,:,:3].astype('int16')+np.rint(m*delta).astype('int16')[:,:,None],0,255)
  assert cv.imwrite(str(work/name),a)
