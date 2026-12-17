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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v183','tracking-v184').replace('追従 v183','追従 v184')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
insert('turnPlates(affectEye,poses,featuresTilt,thinking);',"""
        var lead=withValues(BuildNagi.parameter(model,"ParamNagiTurnLead","左右往復・回転補正",0,16,0),0,16);
        var depth=withValues(BuildNagi.parameter(model,"ParamNagiJawDepth","左右往復・顎先",0,14,0),0,14);
        var shape=withValues(BuildNagi.parameter(model,"ParamNagiJawShape","左右往復・下顎",0,10,0),0,10);
        var corrected=warp("TurnLead",featuresTilt,lead,1,1,(xy,j,k)->{
            xy[j]+=k/1.875f;
        });
        var chin=warp("TurnDepth",corrected,depth,40,1,(xy,j,k)->{
            float stageY=xy[j+1]*.9375f;
            xy[j+1]+=k/1.875f*fade((stageY-147)/32)*fade((235-stageY)/40);
        });
        var jaw=warp("TurnShape",chin,shape,40,8,(xy,j,k)->{
            float stageX=xy[j]*.9375f+20,stageY=xy[j+1]*.9375f;
            xy[j]+=k/1.875f*Math.max(-2,Math.min(2,(stageX-322)/41))*fade((stageY-126)/36)*fade((211-stageY)/35);
        });
        turnPlates(affectEye,poses,jaw,thinking);""")
insert('"Place"+features[i],featuresTilt,poses','"Place"+features[i],corrected,poses')
insert('mouth(places[4],open,width,smile,thought,surprise);',"""
        var lipTurnKey=withValues(BuildNagi.parameter(model,"ParamNagiLipTurn","左右往復・口の位置",-20,0,0),-20,0);
        var shiftedLip=warp("TurnLip",places[4],lipTurnKey,1,1,(xy,j,k)->xy[j]+=k/1.875f);
        mouth(shiftedLip,open,width,smile,thought,surprise);""")
(work/'TrackingModel.java').write_text(s,encoding='utf8')
