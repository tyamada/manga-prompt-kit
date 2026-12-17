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
art=dev/'nagi-fullbody-new-art-v3-wave-midpoints-v2/art'
with (out/'preview/texture-edits.csv').open('wb') as log:
    log.write(b'art_ms,selector,changed_texels,max_weight\n'); log.flush()
    subprocess.run([jdk/'java.exe',Path(__file__).with_name('WaveArt.java'),base,work,art],stdout=log,check=True)
p=work/'TrackingModel.java'
s=p.read_text(encoding='utf8').replace('tracking-v167','tracking-v168').replace('追従 v167','追従 v168')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
s=s.replace(anchor,'''        var leadKey=withValues(BuildNagi.parameter(model,"ParamNagiWaveLead","あいさつ・動き出す直前の袖",0,1,0),0,1);
        var leadSleeve=mesh("WaveLeadArt","WaveLeadArt",179,240,88,300,13,4,BuildNagi.ROOT);
        var leadSleeveXY=BuildNagi.points(179,240,88,300,13,4);
        BuildNagi.setKeys(leadSleeve,List.of(leadKey),new ArrayList<>(List.of(
            new BuildNagi.Form(leadSleeveXY.clone(),101,0f,BuildNagi.CANVAS,List.of(0)),
            new BuildNagi.Form(leadSleeveXY.clone(),101,1f,BuildNagi.CANVAS,List.of(1)))));
'''+anchor)
p.write_text(s,encoding='utf8',newline='\n')
