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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v186','tracking-v187').replace('追従 v186','追従 v187')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import csv,cv2 as cv,numpy as np
ref=dev/'nagi-fullbody-new-art-v3-tracking-v186/preview/alpha45/hair.csv'
track=np.array([float(r['alpha45正面比']) for r in csv.DictReader(ref.open(encoding='utf-8-sig'))]).reshape(97,2,3)
rgb=np.memmap(base/'compare/turn-v186.rgb',dtype='u1',mode='r',shape=(97,960,640,3))
img=cv.resize(rgb[0,:400,160:480,::-1],(640,800),interpolation=cv.INTER_LANCZOS4)
# Sample the idle paint at double scale. Separate the two locks from the fabric.
yy,xx=np.indices((800,640))
code=''
for side,left in enumerate([202,362]):
 x=xx if not side else 649-xx
 lo=np.interp(yy,[350,430,480,510,560,590,620,642,662],[236,234,227,220,215,218,227,239,261])
 hi=np.interp(yy,[350,430,460,500,550,590,613,631,637,660],[258,262,261,256,251,252,258,271,251,265])
 g=img[:,:,1].astype(float)
 mask=(x>=lo-4)&(x<=hi+3)&(yy>=350)&(yy<665)
 mask&=(x<=np.interp(yy,[400,455,466,492,520,570,632,637,662],[263,263,261,259,257,255,271,253,264]))
 alpha=np.clip((176-g)/86,0,1)*mask
 alpha[(yy>655)&(x>lo+3)]=0
 upper=np.minimum(np.clip((x-lo+1)/2,0,1),np.clip((hi-x+1)/2,0,1))
 alpha=np.where(yy<436,upper,alpha)
 alpha=cv.GaussianBlur(alpha,(5,5),.79)*np.clip((yy-383)/23,0,1)
 # Continue the shoulder seam and fill only the portion hidden by the lock.
 seam=519-.36*x-.45*np.maximum(x-235,0)
 fabric=np.where((yy<seam)[:,:,None],[58,45,43],[228,215,224]).astype(float)
 fabric-=np.exp(-((yy-seam)/1.6)**2)[:,:,None]*50
 fabric[yy>480]=[226,214,222]
 # Keep collar piping and the tip of the teal bow continuous.
 fabric-=np.exp(-((yy-seam-6)/1.8)**2)[:,:,None]*24
 fabric-=np.exp(-((x-257-.15*(yy-426))/1.55)**2)[:,:,None]*34*((yy>418)&(yy<466))[:,:,None]
 fabric[(x>=263+abs(yy-468)*.45)&(yy>=460)&(yy<490)]=[113,86,30]
 back=cv.dilate((alpha*255).astype('u1'),np.ones((5,5),'u1'))
 back=cv.GaussianBlur(back,(7,7),1.45)
 back[(x>262)&(yy>450)&(yy<515)]=0
 back=(back*np.clip((yy-393)/27,0,1)).astype('u1')
 # Keep edge texels dark under bilinear filtering.
 col=cv.GaussianBlur(np.where((g<106)[:,:,None],img,[72,55,55]).astype("u1"),(3,3),.65)
 for tag,pix,op in [('Cloth',fabric,back),('Lock',col,alpha*255)]:
  name='Turn'+tag+str(side)
  cv.imwrite(str(work/(name+'.png')),np.dstack([pix,op]).clip(0,255).astype('u1')[350:674,left:left+86])
  moving=tag=='Lock'
  times=list(range(0,97,3)) if moving else [0,3,93,96]
  paths=[]
  for f in times:
   d=track[f,side]*[.68,.84,.85]*min(1,f/5,(96-f)/6)
   paths.append('{'+','.join('%.4ff'%z for z in d)+'}')
  code+="""
        {
            String label="%s";
            float strandx=%d/1.875f,strandy=350/1.875f,w=86/1.875f,h=324/1.875f;
            int strandrows=%d,cols=2;
            var layer=mesh(label,label,strandx,strandy,w,h,strandrows,cols,BuildNagi.ROOT);
            var clock=withValues(turnClock,%s);
            float[][] offsets={%s};
            var keyed=new ArrayList<BuildNagi.Form>();
            for(int t=0;t<offsets.length;t++){
                var xy=BuildNagi.points(strandx,strandy,w,h,strandrows,cols);
                var d=offsets[t];
                for(int j=0;j<xy.length;j+=2){
                    float strandz=xy[j+1]*1.875f;
                    float a=fade((strandz-367)/108),b=fade((strandz-456)/122),c=fade((strandz-570)/91);
                    xy[j]+=%d*(a*d[0]+b*(d[1]-d[0])+c*(d[2]-d[1]))/1.875f;
                }
                keyed.add(new BuildNagi.Form(xy,%d,t==0||t==offsets.length-1?0f:1f,BuildNagi.CANVAS,List.of(t)));
            }
            BuildNagi.setKeys(layer,List.of(clock),keyed);
        }
"""%(name,left+280,27 if moving else 2,','.join(map(str,times)),','.join(paths),int(moving),235 if moving else 234)
key='var progress=Class.forName("com.live2d.util.a.a");'
insert(key,code+key)
insert('var earMove=warp("TurnEarTravel",parent,',"""
        var sideKey=withValues(BuildNagi.parameter(model,"ParamNagiSideJaw","左右往復・下顎の側面",-16,16,0),-16,0,16);
        var lower=warp("TurnLowerSide",parent,sideKey,64,32,(xy,j,k)->{
            float px=xy[j]*.9375f+20,py=xy[j+1]*.9375f;
            float zone=fade((330-px)/15)*fade((px-265)/28)*fade((py-139)/26)*fade((187-py)/13);
            xy[j]+=k*zone/1.875f;
        });
        var earMove=warp("TurnEarTravel",lower,""")
insert('float dist=(px-322)*(k<0?1:-1);','''float dist=(px-322)*(k<0?1:-1);
            if(k>0)xy[j]+=k/1.875f*fade((px-350)/16)*fade((398-px)/18)*fade((py-135)/21)*fade((180-py)/18);''')
insert('xy[j]+=motion*center*fade((py-145)/37)/.9375f;',"""
                  xy[j]+=motion*center*fade((py-145)/37)/.9375f;
                  if(val>0 && val<1){
                      float ease=fade((300-px)/32)*fade((170-py)/18);
                      xy[j]-=ease*(1-val)*4.0f/.9375f;
                  }""")
(work/'TrackingModel.java').write_text(s,encoding='utf8')
