from pathlib import Path
import sys,shutil,subprocess
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work,jdk=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
for pattern in ('TurnArt','MouthArt','BlinkArt'):
    for f in base.glob(pattern+'*.png'):shutil.copy2(f,work/f.name)
subprocess.run([jdk/'java.exe',Path(__file__).with_name('Detail.java'),dev,work],check=True)
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v178','tracking-v179').replace('追従 v178','追従 v179')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
code="""
        for(int f:new int[]{28,48,14}){
            boolean eye=f==14;
            String id="Detail"+f;
            float detailX=(eye?267:291)/.9375f,detailY=(eye?130:162)/.9375f;
            float w=(eye?72:24)/.9375f,h=(eye?22:20)/.9375f;
            var part=mesh(id,id,detailX,detailY,w,h,2,4,BuildNagi.ROOT);
            var points=BuildNagi.points(detailX,detailY,w,h,2,4);
            int start=eye?13:f==28?24:45;
            float[] weights=eye?new float[]{0,1,0}:f==28?
                new float[]{0,.22f,.51f,.78f,1,1,1,1,1,1,1,1,1,.78f,.52f,.23f,0}:
                new float[]{0,.22f,.68f,1,.75f,.32f,0};
            var values=new ArrayList<Float>();
            var forms=new ArrayList<BuildNagi.Form>();
            for(int k=0;k<weights.length;k++){
                int n=start+k;
                float size=f==28?.906f+.074f*weights[k]:f==48?new float[]{2,1.7f,1.31f,1,.71f,.48f,.35f}[k]:1;
                float detailWidth=f==28?.883f+.097f*weights[k]:f==48?1-.065f*(n-48):1;
                float[] xy=points.clone();
                for(int j=0;j<xy.length;j+=2){
                    xy[j]=(303+(xy[j]*.9375f-303)*detailWidth)/.9375f;
                    xy[j+1]=(169.5f+(xy[j+1]*.9375f-169.5f)*size)/.9375f;
                }
                values.add((float)n);
                forms.add(new BuildNagi.Form(xy,175,weights[k],BuildNagi.CANVAS,List.of(k)));
            }
            BuildNagi.setKeys(part,List.of(new BuildNagi.Key((eye?blinkClock:lipClock).parameter(),values,null)),forms);
        }
"""
(work/'TrackingModel.java').write_text(s.replace(anchor,code+anchor),encoding='utf8')
