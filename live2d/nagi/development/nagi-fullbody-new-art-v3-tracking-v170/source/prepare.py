from pathlib import Path
import sys,subprocess
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs

base,work,jdk=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
out=Path(__file__).resolve().parents[1]
(out/'preview').mkdir(exist_ok=True)
art=dev/'nagi-fullbody-new-art-v3-explain-midpoints-v1/art'
with (out/'preview/texture-edits.csv').open('wb') as log:
    log.write(b'art_ms,selector,changed_texels,max_weight\n'); log.flush()
    subprocess.run([jdk/'java.exe',Path(__file__).with_name('ExplainArt.java'),base,work,art],stdout=log,check=True)
p=work/'TrackingModel.java'
s=p.read_text(encoding='utf8').replace('tracking-v169','tracking-v170').replace('追従 v169','追従 v170')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
s=s.replace(anchor,'''        for(int frame:new int[]{9,46,49,52,55,84,87}){
            String name="ExplainArt"+frame;
            var strength=withValues(BuildNagi.parameter(model,"ParamNagi"+name,"説明・右腕 "+frame,0,1,0),0,1);
            var arm=mesh(name,name,120,232,160,380,15,6,BuildNagi.ROOT);
            var armXY=BuildNagi.points(120,232,160,380,15,6);
            BuildNagi.setKeys(arm,List.of(strength),new ArrayList<>(List.of(
                new BuildNagi.Form(armXY.clone(),101,0f,BuildNagi.CANVAS,List.of(0)),
                new BuildNagi.Form(armXY.clone(),101,1f,BuildNagi.CANVAS,List.of(1)))));
        }
'''+anchor)
p.write_text(s,encoding='utf8',newline='\n')
