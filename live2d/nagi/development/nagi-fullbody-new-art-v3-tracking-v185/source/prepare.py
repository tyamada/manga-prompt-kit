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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v184','tracking-v185').replace('追従 v184','追従 v185')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
insert('"左右往復・回転補正",0,16,0),0,16','"左右往復・回転補正",-16,24,0),-16,0,24')
insert('"左右往復・下顎",0,10,0),0,10','"左右往復・下顎",0,22,0),0,22')
insert('"左右往復・口の位置",-20,0,0),-20,0','"左右往復・口の位置",-20,12,0),-20,0,12')
insert('var jaw=warp("TurnShape",chin,shape,40,8,(xy,j,k)->{',"""
        var slideKey=withValues(BuildNagi.parameter(model,"ParamNagiChinSlide","左右往復・下顎の移動",-24,24,0),-24,0,24);
        var slideJaw=warp("TurnJawSlide",chin,slideKey,48,1,(xy,j,k)->{
            float rowY=xy[j+1]*.9375f;
            xy[j]+=k/1.875f*fade((rowY-145)/37)*fade((230-rowY)/34);
        });
        var jaw=warp("TurnShape",slideJaw,shape,40,8,(xy,j,k)->{""")
insert('mouth(shiftedLip,open,width,smile,thought,surprise);',"""
        var lowerKey=withValues(BuildNagi.parameter(model,"ParamNagiLipDrop","左右往復・口の高さ",0,9,0),0,9);
        var lowerLip=warp("TurnLowerLip",shiftedLip,lowerKey,1,1,(xy,j,k)->xy[j+1]+=k/1.875f);
        mouth(lowerLip,open,width,smile,thought,surprise);""")
(work/'TrackingModel.java').write_text(s,encoding='utf8')
