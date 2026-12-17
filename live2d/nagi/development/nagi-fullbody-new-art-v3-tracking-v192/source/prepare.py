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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v191','tracking-v192').replace('追従 v191','追従 v192')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
# Use v191 measurements in the same 640 x 768 comparison coordinates.
import csv,re
audit=dev/'nagi-fullbody-new-art-v3-tracking-v191/preview/hair-audit'
rows=list(csv.DictReader((audit/'frames.csv').open(encoding='utf-8-sig')))
def values(key):return np.array([float(r[key]) for r in rows])
def smooth(a,sigma):
 x=np.arange(len(a))
 w=np.exp(-.5*((x[:,None]-x)/sigma)**2)
 return w@a/w.sum(1)
def java(a):
 return '{'+','.join('{'+','.join('%.4ff'%v for v in row)+'}' for row in a)+'}'
yaw=values('顔向き入力')
# Match the three levels independently without forcing jumps at exposure boundaries.
for i,side in enumerate('左右'):
 start=s.index('String label="TurnLock%d"'%i)
 l=s.index('float[][] offsets=',start)+len('float[][] offsets=')
 h=s.index(';',l)
 controls=[]
 for band in ['襟X','胸X','毛先近傍X']:
  x=values('原画または補間'+side+band)
  baseX=values('単体'+side+band)[0]
  controls.append(smooth(x-baseX,2.25)*.87)
 offsets=np.array(controls).T[::3].copy()
 offsets[[0,-1]]=0
 s=s[:l]+java(offsets)+s[h:]
old='xy[j]+=1*(a*d[0]+b*(d[1]-d[0])+c*(d[2]-d[1])+.41f*d[0]*fade((strandz-382)/79)*fade((562-strandz)/101))/1.875f;'
assert s.count(old)==2
s=s.replace(old,'xy[j]+=(a*d[0]+b*(d[1]-d[0])+c*(d[2]-d[1]))/1.875f;')
# Each supplied yaw exposure has a head and a fringe. Fit one guide to all visits.
idx=np.rint(yaw*4).astype(int)+64
guide=[]
for i in range(129):
 f=np.where(idx==i)[0]
 if not len(f):f=np.array([np.argmin(abs(idx-i))])
 def get(k):return values(k)[f].mean()
 def err(k):return -get('差'+k)
 row=[]
 for j,side in enumerate('左右'):
  edge=get('単体後髪上'+side+'X')
  seam=get('単体後髪接続'+side+'X')
  # Blend toward the silhouette at the shoulder. Reduce outward bumps and fill indents.
  upper=(1 if j==0 else -1)
  anchor=[176,465][j]
  x=.52*err('後髪上'+side+'X')+.48*(anchor+7*upper-edge)
  y=anchor-seam
  row.extend([np.clip(x,-19,19),np.clip(y,-17,17),np.clip(err('頬下'+side+'X')*.44,-9,9),np.clip(err('こめかみ'+side+'X')*.35,-5,5)])
 row.extend([np.clip(.72*err('前髪中央X'),-10,10),np.clip(err('前髪先Y')*.6,-3,3)])
 guide.append(row)
g=np.array(guide)
for j in range(g.shape[1]):
 g[:,j]=.62*g[:,j]+.38*smooth(g[:,j],2) if j in [0,1,4,5] else smooth(g[:,j],2.1)
g[:,8]=.35*g[:,8]+.65*np.array([np.clip(-values('差前髪先X')[np.argmin(abs(idx-i))],-10,10) for i in range(129)])
g[:,8]=smooth(g[:,8],1.1)
g*=np.minimum(1,abs(np.arange(129)-64)/3)[:,None]
insert('var samples=Files.readAllLines(Path.of("turn-plates.csv"));','float[][] hairGuide='+java(g)+';\n        var samples=Files.readAllLines(Path.of("turn-plates.csv"));')
insert('var art=mesh(name,name,x,y,w,h,meshRows,cols,','''gridPoints=gridPoints.clone();
                float[] ctrl=hairGuide[i];
                for(int point=0;point<gridPoints.length;point+=2){
                    int r=point/2/(cols+1), c=point/2%(cols+1);
                    float h0=r*8f/meshRows;
                    int k=c<5?0:4;
                    int edge=Math.min(c,9-c);
                    float dx=0,dy=0;
                    if(edge<=2){
                        if(h0==3)dx=ctrl[k+3];
                        if(h0==5)dx=ctrl[k]*.80f;
                        if(h0==6)dx=ctrl[k+1]*.78f+ctrl[k]*.40f;
                        if(h0==7)dx=ctrl[k+1]*.28f;
                    }
                    if(edge<=2 && h0>=5 && h0<=7 && k==4){
                        float gap=fade((angle-9.75f)/2.20f);
                        dx+=gap*(h0==6?13.5f:h0==5?4.0f:2.0f);
                    }
                    if(edge==3 && h0==5 && isFringe)dx=ctrl[k+2];
                    if((h0==3 || h0==4) && edge>=3){
                        float localX=94+c*51.33333f;
                        float center=324+4.1f*angle;
                        float weight=fade((78-Math.abs(localX-center))/55);
                        dx=ctrl[8]*weight*(h0==3?1f:.62f);
                        dy=ctrl[9]*weight*(h0==3?1f:.58f);
                    }
                    gridPoints[point]+=dx/(1.875f*BuildNagi.WIDTH);
                    gridPoints[point+1]+=dy/(1.875f*BuildNagi.HEIGHT);
                }
                var art=mesh(name,name,x,y,w,h,meshRows,cols,''')
# Short, tapered secondary locks. Anchor before the ear and curl inward below the eyes.
def fork(frames,xs,sign):
 side='Left' if sign==1 else 'Right'
 head='''{
            String id="TurnCheekLockSIDE";
            var ribbon=new java.awt.image.BufferedImage(12,36,java.awt.image.BufferedImage.TYPE_INT_ARGB);
            for(int py=0;py<36;py++)for(int px=0;px<12;px++){
                int val=(int)(8*Math.sin(px*3.14159/11));
                ribbon.setRGB(px,py,0xff393654+0x010101*val);
            }
            ImageIO.write(ribbon,"png",new File(id+".png"));
            var strand=mesh(id,id,310,155,12,36,6,1,BuildNagi.ROOT);
            var curlKeys=withValues(turnClock,KEYS);
            float[] roots={ROOTS};
            var forms=new ArrayList<BuildNagi.Form>();
            for(int t=0;t<roots.length;t++){
                float weight=Math.min(1f,Math.min(t,roots.length-1-t)*.43f);
                float[] pts=new float[28];
                for(int r=0;r<=6;r++){
                    float f=r/6f;
                    float cx=roots[t]+SIGN*(-5+14*f+11*f*f);
                    float thick=(7.8f*(1-f*f)+.26f)*weight;
                    float cy=289+34*f;
                    for(int c=0;c<=1;c++){
                        int off=4*r+2*c;
                        pts[off]=(280+cx+(c-.5f)*thick)/1.875f;
                        pts[off+1]=cy/1.875f;
                    }
                }
                forms.add(new BuildNagi.Form(pts,198,weight,BuildNagi.CANVAS,List.of(t)));
            }
            BuildNagi.setKeys(strand,List.of(curlKeys),forms);
        }
        '''
 return head.replace('SIDE',side).replace('KEYS',','.join(map(str,frames))).replace('ROOTS',','.join(map(str,xs))).replace('SIGN',str(sign))
marker='var progress=Class.forName'
insert(marker,fork(range(62,83),[266,271,276,280,284,287,290,292,294,295,295,295,294,293,291,288,285,281,278,273,269],1)+fork(range(11,37),[390,384,379,374,369,366,363,361,359,358,357,356,356,356,356,357,358,359,360,362,364,367,371,376,381,386],-1)+marker)
(work/'TrackingModel.java').write_text(s,encoding='utf8')
