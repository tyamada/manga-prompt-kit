from pathlib import Path
import sys,subprocess,csv
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work,jdk=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
out=Path(__file__).resolve().parents[1]
art=dev/'nagi-fullbody-new-art-v3-turn-midpoints-v1/art'
log=out/'preview/texture-edits.csv'
log.parent.mkdir(exist_ok=True)
with log.open('wb') as stream:
    stream.write(b'frame,hair_texels,ribbon_texels,blouse_texels\n')
    stream.flush()
    subprocess.run([jdk/'java.exe',Path(__file__).with_name('TurnArt.java'),base,work,art],stdout=stream,check=True)
frames=[int(r['frame']) for r in csv.DictReader(log.read_text().splitlines())]
assert len(set(frames))==29 and frames==sorted(frames)
angles=[float(r[1]) for r in csv.reader((base/'compare/turn-v175.csv').read_text().splitlines())]
assert len(angles)==97
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v175','tracking-v176').replace('追従 v175','追従 v176')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
code="""
        // TurnCheck is the only motion driving this timeline (also used by the continuity preview).
        var turnClock=BuildNagi.parameter(model,"ParamNagiTurnArt","顔の左右往復・原画",0,96,0);
        int[] marks={MARKS};
        float[] yawByFrame={ANGLES};
        for(int k=1;k<marks.length-1;k++){
            int f=marks[k];
            String name="TurnArt"+f;
            float left=140/.9375f,w=320/.9375f,h=384/.9375f;
            var layer=mesh(name,name,left,0,w,h,12,10,BuildNagi.ROOT);
            var points=BuildNagi.points(left,0,w,h,12,10);
            var clock=withValues(turnClock,marks[k-1],f,marks[k+1]);
            var keyed=new ArrayList<BuildNagi.Form>();
            for(int t=0;t<3;t++){
                var xy=points.clone();
                float delta=yawByFrame[marks[k+t-1]]-yawByFrame[f];
                for(int i=0;i<xy.length;i+=2){
                    float px=xy[i]*.9375f+20,py=xy[i+1]*.9375f;
                    float fringe=fade((py-46)/66)*(1-fade((py-130)/86));
                    float side=fade((Math.abs(px-320)-24)/52);
                    xy[i]+=delta*fringe*(1.4f-.95f*side)/.9375f;
                }
                keyed.add(new BuildNagi.Form(xy,225,t==1?1f:0f,BuildNagi.CANVAS,List.of(t)));
            }
            BuildNagi.setKeys(layer,List.of(clock),keyed);
        }
""".replace('MARKS',','.join(map(str,[0,*frames,96]))).replace('ANGLES',','.join(f'{a:.6f}f' for a in angles))
(work/'TrackingModel.java').write_text(s.replace(anchor,code+anchor),encoding='utf8')
