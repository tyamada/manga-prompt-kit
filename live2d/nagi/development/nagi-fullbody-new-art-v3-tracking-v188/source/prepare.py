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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v187','tracking-v188').replace('追従 v187','追従 v188')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
# Gradients on regular UV grids. The boundaries are posed in the model.
for name,colour,opacity in [('White',(255,251,251),255),('Ink',(46,31,30),255),('Rim',(87,63,76),96)]:
 y,x=np.indices((60,120))
 a=np.full((60,120,4),(*colour,opacity),float)
 if name=='White':a[:,:,:3]-=np.exp(-y[:,:,None]/12)*40
 a[:,:,3]*=np.clip(np.minimum(y,59-y)/(17 if name!="White" else 6),0,1)*np.clip(np.minimum(x,119-x)/3,0,1)
 cv.imwrite(str(work/('Profile'+name+'.png')),a.astype('u1'))
# Leave the iris, gaze, face placement and eye-level correction in the same coordinate space.
s=s.replace('form.setOpacity(1);','''form.setOpacity(name.startsWith("StandardLids")?1-key.values().get(i):
                            name.startsWith("ProfileLids")?key.values().get(i):1);''',1)
insert('eye("R",places[0],','''var contourMode=withValues(BuildNagi.parameter(model,"ParamNagiLidStyle","左右往復・まぶた",0,1,0),0,1);
        var standardR=warp("StandardLidsR",places[0],contourMode,1,1,(xy,j,k)->{});
        var standardL=warp("StandardLidsL",places[1],contourMode,1,1,(xy,j,k)->{});
        eye("R",standardR,''')
insert('eye("L",places[1],','eye("L",standardL,')
key='var progress=Class.forName("com.live2d.util.a.a");'
insert(key,'''profileEye("R",places[0],eyeR,gazeX,gazeY,affectEye,contourMode,thinking);
        profileEye("L",places[1],eyeL,gazeX,gazeY,affectEye,contourMode,thinking);
        '''+key)
insert('var aperturePlace=thinkEyeWarp(side,place,open,thinking);','var aperturePlace=thinkEyeWarp(side,place,open,thinking,false);')
insert('CDeformerGuid thinkEyeWarp(String side,CDeformerGuid parent,BuildNagi.Key open,BuildNagi.Key thinking){','CDeformerGuid thinkEyeWarp(String side,CDeformerGuid parent,BuildNagi.Key open,BuildNagi.Key thinking,boolean level){')
insert('String name="ThinkEyeAperture"+side;', 'String name=(level?"TurnEyeHeight":"ThinkEyeAperture")+side;')
insert('var samples=List.of(0f,.25f,.5f,1f);','var samples=level?open.values():List.of(0f,.25f,.5f,1f);')
insert('motion[0]+ly*(motion[1]-1)+lx*motion[2]', 'motion[0]+(level?0:ly*(motion[1]-1)+lx*motion[2])')
key='void run() throws Exception {'
insert(key,"""
    void profileEye(String side,CDeformerGuid place,BuildNagi.Key open,BuildNagi.Key gx,BuildNagi.Key gy,
                    BuildNagi.Key yaw,BuildNagi.Key mode,BuildNagi.Key thinking) throws Exception {
        var shown=warp("ProfileLids"+side,place,mode,1,1,(xy,j,k)->{});
        var parent=thinkEyeWarp(side,shown,open,thinking,true);
        var aperture=withValues(open,0,.12f,.23f,.5f,.79f,1);
        var angle=withValues(yaw,-16,-12,-8,0,8,12,16);
        var white=face("TurnWhite"+side,"ProfileWhite",30,15,2,16,parent);
        var iris=face("TurnIris"+side,"Iris"+side,12,12,2,2,parent);
        var rim=face("TurnRim"+side,"ProfileRim",30,15,1,16,parent);
        var ink=face("TurnLash"+side,"ProfileInk",30,15,1,16,parent);
        iris.getClipGuidList().add(white.getGuid());
        featureForms(iris,List.of(gx,gy,withValues(open,0,.12f,.23f,.5f,1)),151,12,12,2,2,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){xy[i]+=v.get(0)*6.3f;xy[i+1]+=v.get(1)*3.4f;}
            return fade((v.get(2)-.18f)/.26f);
        });
        int col=side.equals("R")?0:1;
        for(int part=0;part<3;part++){
            final int p=part;
            featureForms(p==0?white:p==1?rim:ink,List.of(aperture,angle),p==0?150:p==1?152:153,30,15,p==0?2:1,16,(xy,v)->{
                float o=v.get(0),a=v.get(1);
                float width=(float)artKeys.get(a)[11+col];
                float far=fade((1-width)/.48f);
                float wide=width+.035f*far;
                float u=fade((o-.13f)/.87f);
                for(int i=0;i<xy.length;i+=2){
                    float t=(xy[i]-CX)/30+.5f,q=(xy[i+1]-CY)/15+.5f;
                    if(col==0)t=1-t;
                    float h=p==2?t*1.11f:t;
                    float z=Math.min(h,1),arc=4*z*(1-z);
                    float slope=1.1f-3.15f*z;
                    float top=slope-(4.24f+.04f*far)*arc;
                    float bottom=slope+5.90f*(float)Math.pow(arc,.49);
                    float shut=4.4f-4.1f*z+1.14f*arc;
                    float line=shut+u*(top-shut)-Math.max(h-1,0)*17;
                    float weight=(float)Math.pow(Math.max(0,Math.sin(Math.PI*t)),.58);
                    float thick=weight*(1.12f+2.65f*t+1.63f*fade((t-.62f)/.24f)+(1-u)*.76f*fade((t-.36f)/.25f))+.69f;
                    float low=shut+u*(bottom-shut);
                    float y=p==0?line-.33f+(Math.max(.02f,low-line)+.33f)*q:
                        p==1?low+(q-.5f)*(1.12f+.55f*t):
                        line+(q-.63f)*thick;
                    xy[i]=CX+(col==0?-1:1)*(h-.5f)*24.7f*wide;
                    xy[i+1]=CY+y;
                }
                return p==2?1:fade((o-.20f)/.28f);
            });
        }
    }

    """+key)
(work/'TrackingModel.java').write_text(s,encoding='utf8')
