from pathlib import Path
import sys,shutil,subprocess,json
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work,jdk=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
for f in base.glob('TurnArt*.png'):shutil.copy2(f,work/f.name)
out=Path(__file__).resolve().parents[1]
art=dev/'nagi-fullbody-new-art-v3-mouth-midpoints-v1/art'
log=out/'preview/texture-edits.csv'
log.parent.mkdir(exist_ok=True)
with log.open('wb') as stream:
    stream.write(b'frame,lip_texels,eye_texels\n');stream.flush()
    subprocess.run([jdk/'java.exe',Path(__file__).with_name('MouthArt.java'),art,work],stdout=stream,check=True)
m=json.loads((dev/'nagi-fullbody-new-art-v3-tracking-v177/runtime/motions/ContinuityCheck.motion3.json').read_text())
s=next(c['Segments'] for c in m['Curves'] if c['Id']=='ParamMouthOpenY')
openings=([s[1]]+s[4::3])[504:]
assert len(openings)==63
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v177','tracking-v178').replace('追従 v177','追従 v178')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
code="""
        var lipClock=BuildNagi.parameter(model,"ParamNagiMouthArt","口の開閉・原画",0,62,0);
        var blinkClock=BuildNagi.parameter(model,"ParamNagiBlinkArt","口の開閉・まばたき原画",0,62,0);
        float[] opening={OPENINGS};
        // Each layer follows the aperture between drawings. Hold F26 through the open plateau.
        int[][] spans={{0,3,6},{3,6,9},{6,9,11},{9,11,13},{11,13,15},{13,15,20},
            {15,20,23},{20,23,26},{23,26,38},{36,38,40},{38,40,48},{48,51,53}};
        for(var span:spans){
            int first=span[0],f=span[1],last=span[2];
            String id="MouthArt"+f;
            float x0=291/.9375f,y0=162/.9375f,w=24/.9375f,h=20/.9375f;
            var lip=mesh(id,id,x0,y0,w,h,4,5,BuildNagi.ROOT);
            var vertices=BuildNagi.points(x0,y0,w,h,4,5);
            var values=new ArrayList<Float>();
            var frames=new ArrayList<BuildNagi.Form>();
            for(int n=first;n<=last;n++){
                float weight=n<=f?(n-first)/(float)(f-first):(last-n)/(float)(last-f);
                if(f==26 && n>=f)weight=n<=36?1:(38-n)/2f;
                float scale=Math.max(.45f,Math.min(1.55f,(.14f+opening[n])/(.14f+opening[f])));
                var xy=vertices.clone();
                for(int j=1;j<xy.length;j+=2){
                    float py=xy[j]*.9375f;
                    xy[j]=(169+(py-169)*scale)/.9375f;
                }
                values.add((float)n);
                frames.add(new BuildNagi.Form(xy,172,weight,BuildNagi.CANVAS,List.of(n-first)));
            }
            BuildNagi.setKeys(lip,List.of(new BuildNagi.Key(lipClock.parameter(),values,null)),frames);
        }
        for(int f:new int[]{9,11,13,15}){
            String id="BlinkArt"+f;
            float x0=267/.9375f,y0=130/.9375f,w=72/.9375f,h=22/.9375f;
            var part=mesh(id,id,x0,y0,w,h,3,8,BuildNagi.ROOT);
            var vertices=BuildNagi.points(x0,y0,w,h,3,8);
            var blinkKeys=withValues(blinkClock,f==13?11:f-1,f,f==11?13:f+1);
            var frames=new ArrayList<BuildNagi.Form>();
            for(int k=0;k<3;k++){
                float alpha=k==1?1:0;
                frames.add(new BuildNagi.Form(vertices.clone(),174,alpha,BuildNagi.CANVAS,List.of(k)));
            }
            BuildNagi.setKeys(part,List.of(blinkKeys),frames);
        }
""".replace('OPENINGS',','.join(f'{a:.7f}f' for a in openings))
(work/'TrackingModel.java').write_text(s.replace(anchor,code+anchor),encoding='utf8')
