from pathlib import Path
import sys,shutil
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
for pattern in ('TurnArt','MouthArt','BlinkArt','Detail'):
    for f in base.glob(pattern+'*.png'):shutil.copy2(f,work/f.name)
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v179','tracking-v180').replace('追従 v179','追従 v180')
# Keep the original tilt grid at the centre key, with no additional resampling.
start=s.index('    CDeformerGuid warp(')
end=s.index('    static BuildNagi.Key withValues',start)
method=s[start:end].replace('Guid warp(','Guid cheekWarp(')
anchor='        for(int i=0;i<key.values().size();i++){'
assert method.count(anchor)==1
method=method.replace(anchor,"""
        var cheek=withValues(BuildNagi.parameter(model,"ParamNagiContour","左右往復・頬と顎先",-12,12,0),-12,0,12);
        var contour=new KeyformBindingSource(grid);
        contour.setParameterGuid(cheek.parameter().getGuid());
        contour.setInterpolationType(InterpolationType.LINEAR);
        contour.setKeys(new ArrayList<>(cheek.values()));
        grid.getKeyformBindings().add(contour);
        for(int h=0;h<cheek.values().size();h++)
"""+anchor)
method=method.replace('            var form=new CWarpDeformerForm',"""
            float dx=cheek.values().get(h)/1.875f;
            if(dx!=0)for(int j=0;j<xy.length;j+=2){
                int row=j/2/(cols+1),col=j/2%(cols+1);
                float side=Math.abs(col-13);
                float gain=switch(row){
                    case 5 -> .04f;
                    case 6 -> .18f;
                    case 7 -> .32f;
                    case 8 -> .45f;
                    case 9 -> .67f;
                    case 10 -> side==0?.12f:1f;
                    case 11 -> 1f;
                    case 12 -> .12f;
                    default -> 0f;
                };
                xy[j]+=dx*gain*fade((4.25f-side)/2.2f);
            }
            var form=new CWarpDeformerForm""").replace('new KeyOnParameter(binding,i)))','new KeyOnParameter(binding,i),new KeyOnParameter(contour,h)))')
s=s[:end]+method+s[end:]
s=s.replace('featuresTilt=warp(', 'featuresTilt=cheekWarp(')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
