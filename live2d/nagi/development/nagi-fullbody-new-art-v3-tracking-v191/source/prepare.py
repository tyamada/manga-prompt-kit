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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v190','tracking-v191').replace('追従 v190','追従 v191')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
# Screen left and right: slope compensation (model units) and open span.
insert('for(int part=0;part<3;part++){','''var tip=face("TurnFlick"+side,"ProfileInk",30,15,1,4,parent);
        float[][] lineKeys={
            {.94f,2.48f,.99f,.98f},
            {1.12f,2.10f,.91f,.945f},
            {1.44f,1.68f,.96f,.96f},
            {1.68f,1.88f,.97f,.96f},
            {1.40f,1.85f,.948f,.951f},
            {1.73f,2.16f,.95f,.96f},
            {1.98f,2.01f,.97f,.97f},
            {3.10f,1.90f,.993f,.99f},
            {4.18f,1.52f,.916f,.93f}
        };
        for(int part=0;part<4;part++){''')
insert('p==1?rim:ink,List.of(aperture,angle),p==0?150:p==1?152:153,30,15,p==0?2:1,16,',
       'p==1?rim:p==2?ink:tip,List.of(aperture,angle),p==0?150:p==1?152:p==2?153:154,30,15,p==0?2:1,p==3?4:16,')
insert('float h=p==2?t*1.11f:t;', 'float h=p==2?t*1.11f:p==3?.75f+.29f*t:t;')
insert('float shut=4.05f','''float correction=lineKeys[slot][col];
                    top+=correction*(z-.50f);
                    bottom+=(.42f*correction+.10f)*(z-.50f)*(.45f+.55f*arc)+correction*(z-.50f)*.55f*shoulder;
                    float shut=4.05f''')
insert('float low=shut+u*(bottom-shut);','''float newWeight=2.04f+1.04f*fade(t/.30f)+.35f*fade((t-.52f)/.14f);
                    newWeight*=1-.70f*fade((t-.79f)/.21f);
                    thick+=u*(newWeight-thick);
                    float low=shut+u*(bottom-shut);''')
insert('p==1?low+(q-.5f)*(1.12f+.55f*t):','''p==1?low+(q-.5f)*(1.12f+.55f*t+u*(.26f+.47f*fade((t-.62f)/.25f))):
                        p==3?line-u*(.18f+1.78f*t*t)+(q-.5f)*(2.16f-1.31f*t):''')
insert('*(1+u*(shape[k]-1))+(slot==8 && col==0 ? -1.72f*u:0);','''*(1+u*(shape[k]*lineKeys[slot][2+col]-1))+(slot==8 && col==0 ? -.34f*u:0);''')
insert('return p==2?1:fade((o-.20f)/.28f);','return p==2?1:p==3?fade((o-.53f)/.41f):fade((o-.20f)/.28f);')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
