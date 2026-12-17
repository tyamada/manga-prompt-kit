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
art=dev/'nagi-fullbody-new-art-v3-wave-midpoints-v1/art'
with (out/'preview/texture-edits.csv').open('wb') as log:
    log.write(b'art_ms,selector,changed_texels\n'); log.flush()
    subprocess.run([jdk/'java.exe',Path(__file__).with_name('WaveArt.java'),base,work,art],stdout=log,check=True)
p=work/'TrackingModel.java'
s=p.read_text(encoding='utf8').replace('tracking-v166','tracking-v167').replace('追従 v166','追従 v167')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
assert s.count(anchor)==1
s=s.replace(anchor,'''        var entryKey=withValues(BuildNagi.parameter(model,"ParamNagiWaveEntry","あいさつ・袖の入り",0,1,0),0,1);
        var sleeve=mesh("WaveEntryArt","WaveEntryArt",179,240,88,300,13,4,BuildNagi.ROOT);
        var sleeveXY=BuildNagi.points(179,240,88,300,13,4);
        BuildNagi.setKeys(sleeve,List.of(entryKey),new ArrayList<>(List.of(
            new BuildNagi.Form(sleeveXY.clone(),101,0f,BuildNagi.CANVAS,List.of(0)),
            new BuildNagi.Form(sleeveXY.clone(),101,1f,BuildNagi.CANVAS,List.of(1)))));
'''+anchor)
p.write_text(s,encoding='utf8',newline='\n')
