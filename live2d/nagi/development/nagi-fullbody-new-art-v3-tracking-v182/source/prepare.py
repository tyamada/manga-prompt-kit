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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v181','tracking-v182').replace('追従 v181','追従 v182')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
anchor='        var eyeL=withValues'
insert(anchor,"""
        // Translate the entire eye, including masks, lashes, iris and closed line.
        for(int e=0;e<2;e++){
            String side=e==0?"R":"L";
            var lift=withValues(BuildNagi.parameter(model,"ParamNagiLevel"+side,"目の高さ "+side,-8,20,0),-8,0,20);
            places[e]=warp("LevelEye"+side,places[e],lift,1,1,(xy,j,k)->xy[j+1]+=k/1.875f);
        }
"""+anchor)
(work/'TrackingModel.java').write_text(s,encoding='utf8')
