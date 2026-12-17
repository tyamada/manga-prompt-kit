from pathlib import Path
import sys,shutil
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
for f in base.glob('TurnArt*.png'):shutil.copy2(f,work/f.name)
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v176','tracking-v177').replace('追従 v176','追従 v177')
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('    BuildNagi.Key shiftHands;', '    BuildNagi.Key turnClean,offset;\n    BuildNagi.Key shiftHands;')
edit('featureForms(brow,List.of(value,yaw,thinking),','featureForms(brow,List.of(value,yaw,thinking,turnClean),')
edit('return 1-fade(v.get(2)/.45f);','return (1-v.get(3))*(1-fade(v.get(2)/.45f));')
edit('        String[] features=', '''        // The turn plates already include the neutral brow. Keep the thought brow separate.
        turnClean=withValues(BuildNagi.parameter(model,"ParamNagiTurnClean","左右往復・原画の眉",0,1,0),0,1);
        offset=withValues(BuildNagi.parameter(model,"ParamNagiTurnOffset","左右往復・目と口の位置",-8,8,0),-8,0,8);
        String[] features=''')
edit('        for(int j=0;j<frameKeys.size();j++)for(int i=0;i<yaw.values().size();i++){',"""
        var horizontal=new KeyformBindingSource(grid);
        horizontal.setParameterGuid(offset.parameter().getGuid());
        horizontal.setInterpolationType(InterpolationType.LINEAR);
        horizontal.setKeys(new ArrayList<>(offset.values()));
        grid.getKeyformBindings().add(horizontal);
        for(int h=0;h<offset.values().size();h++)
        for(int j=0;j<frameKeys.size();j++)for(int i=0;i<yaw.values().size();i++){""")
edit('                xy[point+1]+=j<2?',"""                if(j<2 && (col==0||col==2||col==8))xy[point]+=offset.values().get(h)/1.875f;
                xy[point+1]+=j<2?""")
edit('new KeyOnParameter(angle,i),new KeyOnParameter(frame,j)))','new KeyOnParameter(angle,i),new KeyOnParameter(frame,j),new KeyOnParameter(horizontal,h)))')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
