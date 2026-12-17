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
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v189','tracking-v190').replace('追従 v189','追従 v190')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
import numpy as np,cv2 as cv
for f in base.glob("Turn*.png"):
 if f.stem.startswith(('TurnCloth','TurnLock')):shutil.copy2(f,work/f.name)
for f in base.glob('Profile*.png'):shutil.copy2(f,work/f.name)
# Nine yaw anchors. Each row holds horizontal scale, vertical inset
# (model units per lid), upper and lower curvature offsets per side.
insert('var angle=withValues(yaw,-16,-12,-8,0,8,12,16);','''var angle=withValues(yaw,-15,-12,-8,-4,0,4,8,12,15);
        float[][] shapes={
            {.84f,1.81f,1.20f,.08f, 1.01f,1.88f,.12f,.55f},
            {.81f,1.03f,.23f,-.95f, .94f,.89f,.75f,-.10f},
            {.90f,1.18f,-.22f,-.61f, .94f,1.14f,-.11f,.25f},
            {.97f,1.24f,.32f,-.28f, .84f,1.34f,-.36f,-1.22f},
            {.91f,.78f,.86f,-.27f, .93f,.78f,.08f,.61f},
            {.92f,.97f,.88f,-.48f, .97f,.97f,-.25f,.62f},
            {.96f,1.20f,.30f,-.61f, 1.04f,1.02f,-.60f,.67f},
            {1.02f,1.07f,.85f,.93f, 1.04f,.78f,.03f,-.27f},
            {1.22f,1.49f,1.01f,2.47f, .94f,1.17f,.15f,.06f}
        };''')
insert('float width=(float)artKeys.get(a)[11+col];','''int slot=Math.round(a/4)+4, k=col*4;
                float[] shape=shapes[slot];
                float width=(float)artKeys.get(Math.abs(a)==15?Math.signum(a)*16:a)[11+col];
                if(Math.abs(a)==15)width+=.25f*((float)artKeys.get(Math.signum(a)*12)[11+col]-width);''')
insert('float shut=4.05f','''float shoulder=1-arc;
                    top+=arc*(shape[k+1]+shoulder*shape[k+2]);
                    bottom-=arc*(shape[k+1]+shoulder*shape[k+3]);
                    float shut=4.05f''')
insert('24.7f*wide;', '24.7f*wide*(1+u*(shape[k]-1))+(slot==8 && col==0 ? -1.72f*u:0);')
(work/'TrackingModel.java').write_text(s,encoding='utf8')
