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
art=dev/'nagi-fullbody-new-art-v3-shift-midpoints-v1/art'
with (out/'preview/texture-edits.csv').open('wb') as log:
    log.write(b'art_ms,selector,changed_texels,max_weight\n'); log.flush()
    subprocess.run([jdk/'java.exe',Path(__file__).with_name('ShiftArt.java'),base,work,art],stdout=log,check=True)
p=work/'TrackingModel.java'
s=p.read_text(encoding='utf8').replace('tracking-v173','tracking-v174').replace('追従 v173','追従 v174')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
s=s.replace(anchor,'''        for(int frame:new int[]{3,31,34,71,77,94,96,99}){
            String name="ShiftArt"+frame;
            var strength=withValues(BuildNagi.parameter(model,"ParamNagi"+name,"重心移動・袖とひだ "+frame,0,1,0),0,1);
            var arm=mesh(name,name,160,232,320,380,15,12,BuildNagi.ROOT);
            var armXY=BuildNagi.points(160,232,320,380,15,12);
            BuildNagi.setKeys(arm,List.of(strength),new ArrayList<>(List.of(
                new BuildNagi.Form(armXY.clone(),101,0f,BuildNagi.CANVAS,List.of(0)),
                new BuildNagi.Form(armXY.clone(),101,1f,BuildNagi.CANVAS,List.of(1)))));
        }
'''+anchor)
p.write_text(s,encoding='utf8',newline='\n')
