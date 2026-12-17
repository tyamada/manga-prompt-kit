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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v188','tracking-v189').replace('追従 v188','追従 v189')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
# Keep the pupil on its original pivot. Extend primarily at the outer corner.
insert('float h=p==2?t*1.11f:t;', '''float front=1-fade(Math.abs(a)/12f);
                    float extra=(.135f*front+.032f*far)*u;
                    float h=p==2?t*1.11f:t;''')
insert('(h-.5f)*24.7f*wide','((h-.5f)+extra*(h-.18f))*24.7f*wide')
insert('slope-(4.24f+.04f*far)*arc','slope-.69f-(3.68f+.03f*far)*arc')
insert('slope+5.90f*(float)Math.pow(arc,.49)','slope+(7.1f-.70f*far)*(float)Math.pow(arc,.68)')
insert('4.4f-4.1f*z+1.14f*arc','4.05f-3.10f*z+1.04f*arc')
insert('1.12f+2.65f*t+1.63f*fade((t-.62f)/.24f)+(1-u)*.76f*fade((t-.36f)/.25f)',
       '.95f+2.78f*t+2.14f*fade((t-.55f)/.22f)+(1-u)*1.80f*fade((t-.40f)/.23f)')
insert('xy[j]-=ease*(1-val)*4.0f/.9375f;', '''xy[j]-=ease*(1-val)*4.35f/.9375f;
                      float returnWidth=fade((py-149)/16)*fade((191-py)/14)*fade((Math.abs(px-324)-4)/15);
                      xy[j]+=Math.signum(px-324)*returnWidth*2.75f*fade((val-.15f)/.52f)/.9375f;''')
# Apply extra follow to the collar only. The lower two guides stay fixed.
old='a*d[0]+b*(d[1]-d[0])+c*(d[2]-d[1])'
assert s.count(old)==4
s=s.replace(old,old+'+.41f*d[0]*fade((strandz-382)/79)*fade((562-strandz)/101)')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
