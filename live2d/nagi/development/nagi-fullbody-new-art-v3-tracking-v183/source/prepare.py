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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v182','tracking-v183').replace('追従 v182','追従 v183')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
insert(anchor,"""
        // A single continuous nose stroke over the baked plate, for the turn check only.
        var showNose=withValues(BuildNagi.parameter(model,"ParamNagiNoseOn","左右往復・鼻の差替",0,1,0),0,1);
        var slideNose=withValues(BuildNagi.parameter(model,"ParamNagiNoseX","左右往復・鼻先",-84,84,0),-84,-60,-30,0,30,60,84);
        var maskNose=withValues(BuildNagi.parameter(model,"ParamNagiNoseBase","左右往復・鼻の下地",-90,90,0),-90,0,90);
        var sizeNose=withValues(BuildNagi.parameter(model,"ParamNagiNoseWidth","左右往復・下地幅",10,26,16),10,26);
        for(boolean ink:new boolean[]{false,true}){
            String nose_id=ink?"NoseProfile":"NoseGround";
            // BuildNagi.sprite uses one scale for both axes. Match the 16:20 mesh.
            int tw=128,th=160;
            var tex=new java.awt.image.BufferedImage(tw,th,java.awt.image.BufferedImage.TYPE_INT_ARGB);
            for(int j=0;j<th;j++)for(int i=0;i<tw;i++){
                double nose_x=(i+.5)/tw-.5,nose_y=(j+.5)/th;
                int rgb=0xfbd9cd;
                double alpha;
                if(!ink){
                    alpha=fade((float)((.5-Math.abs(nose_x))/.18))*fade((float)(nose_y/.125))*fade((float)((1-nose_y)/.16));
                }else{
                    // Diffuse ridge light and a tapered lower stroke on one flexible surface.
                    nose_x*=10;nose_y*=15;
                    double light=.61*Math.exp(-nose_x*nose_x/1.20-Math.pow((nose_y-5.2)/1.95,2));
                    double line=.33*Math.exp(-nose_x*nose_x/.54-Math.pow((nose_y-9.5)/1.52,2));
                    if(line>light){rgb=0x754335;alpha=line;}
                    else{rgb=0xfff9ef;alpha=light;}
                }
                tex.setRGB(i,j,((int)Math.round(255*alpha)<<24)|rgb);
            }
            ImageIO.write(tex,"png",new File(nose_id+".png"));
            int nose_rows=ink?3:1;
            var nose_part=mesh(nose_id,nose_id,294/.9375f,144/.9375f,16/.9375f,20/.9375f,nose_rows,1,BuildNagi.ROOT);
            var nose_forms=new ArrayList<BuildNagi.Form>();
            var shifts=ink?slideNose:maskNose;
            for(int on=0;on<2;on++)for(int k=0;k<shifts.values().size();k++)for(int w=0;w<(ink?1:2);w++){
                float nose_dx=shifts.values().get(k);
                float nose_width=ink?10:sizeNose.values().get(w);
                float nose_turn=nose_dx/77f;
                float nose_top=ink?148-1.55f*Math.abs(nose_turn):143;
                var nose_xy=BuildNagi.points((302.5f+nose_dx/2-nose_width/2)/.9375f,nose_top/.9375f,nose_width/.9375f,(ink?15:21)/.9375f,nose_rows,1);
                if(ink)for(int j=0;j<nose_xy.length;j+=2){
                    float nose_side=j%4==0?-1:1;
                    float bend=new float[]{-4,-2.6f,.48f,-3.6f}[j/4];
                    nose_xy[j]+=(nose_turn*bend+nose_side*Math.abs(nose_turn)*.65f)/.9375f;
                }
                nose_forms.add(new BuildNagi.Form(nose_xy,ink?228:227,on,BuildNagi.CANVAS,
                    ink?List.of(k,on):List.of(k,w,on)));
            }
            BuildNagi.setKeys(nose_part,ink?List.of(shifts,showNose):List.of(shifts,sizeNose,showNose),nose_forms);
        }
"""+anchor)
(work/'TrackingModel.java').write_text(s,encoding='utf8')
