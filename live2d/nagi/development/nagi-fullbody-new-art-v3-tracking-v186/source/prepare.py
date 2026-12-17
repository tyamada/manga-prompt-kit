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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v185','tracking-v186').replace('追従 v185','追従 v186')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import json
# Retain full tessellation for every sampled fringe. Compact only unused yaw samples.
motion=json.loads((dev/'nagi-fullbody-new-art-v3-tracking-v185/runtime/motions/ContinuityCheck.motion3.json').read_text(encoding='utf8'))
angles=next(c for c in motion['Curves'] if c['Id']=='ParamAngleX')['Segments'][1::3]
used=sorted(set(round(64+4*x) for x in angles))
insert('var localCheek=warp("TurnRightCheek",parent,',"""
        var keep=java.util.Set.of("""+','.join(map(str,used))+""");
        var earKey=withValues(BuildNagi.parameter(model,"ParamNagiEarTravel","左右往復・耳の移動",-34,34,0),-34,0,34);
        var cheekTravel=withValues(BuildNagi.parameter(model,"ParamNagiCheekTravel","左右往復・頬の輪郭",-18,18,0),-18,0,18);
        var earMove=warp("TurnEarTravel",parent,earKey,64,26,(xy,j,k)->{
            float px=xy[j]*.9375f+20,py=xy[j+1]*.9375f;
            float dist=(px-322)*(k>0?1:-1);
            float gain=fade((dist-16)/25)*fade((102-dist)/34);
            xy[j]+=k/1.875f*gain*fade((py-92)/34)*fade((184-py)/27);
        });
        var contourMove=warp("TurnCheekTravel",earMove,cheekTravel,64,26,(xy,j,k)->{
            float px=xy[j]*.9375f+20,py=xy[j+1]*.9375f;
            float dist=(px-322)*(k<0?1:-1);
            float gain=fade((dist-12)/22)*fade((92-dist)/30);
            xy[j]+=k/1.875f*gain*fade((py-135)/21)*fade((185-py)/18);
        });
        var localCheek=warp("TurnRightCheek",contourMove,""")
insert('var art=mesh(name,name,x,y,w,h,rows,cols,cheekPlate?localCheek:parent);',"""
                boolean isFringe=layer.equals("Fringe");
                int meshRows=isFringe&&!keep.contains(i)?4:rows;
                float[] gridPoints=meshRows==rows?points:BuildNagi.local(BuildNagi.points(x,y,w,h,meshRows,cols));
                var art=mesh(name,name,x,y,w,h,meshRows,cols,isFringe?(cheekPlate?localCheek:parent):(cheekPlate?localCheek:contourMove));""")
insert('points.clone(),layer.equals("Fringe")?197:119','gridPoints.clone(),layer.equals("Fringe")?197:119')
insert('k==9?1.5f:k==8?3f:4f','k==9?2.35f:k==8?2.95f:3.65f')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
