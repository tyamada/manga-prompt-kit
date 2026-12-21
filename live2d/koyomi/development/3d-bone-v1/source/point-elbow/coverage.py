"""Check every millisecond with an active underlay, including the beginning."""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,sys.argv[1])
import check_core as core
out=Path(sys.argv[2])
folder=out/'expanded'/'koyomi-bone-v1-integrated'
m=core.Model(folder)
c={z['Id']:core.curve(z['Segments']) for z in json.loads((folder/'point.motion3.json').read_text())['Curves']}
j=m.names.index('PointArmElbowUnderR')
tex,uv,ind=m.meshes[j]
empty=(np.zeros((2,2,4),np.uint8),np.zeros_like(uv),ind)
board=Image.new('RGB',(960,360))
samples=0;diff=[]
for ms in range(2861):
    p={k:f(ms/1000) for k,f in c.items()}
    m.update(p)
    if m.opac[j]<=.001:continue
    samples+=1
    def crop():return m.draw(p,(240,180),(512-240,768-450),512)
    pic=crop()
    if ms in [402,414,430,444,2842,2848,2855,2859]:
        i=[402,414,430,444,2842,2848,2855,2859].index(ms)
        board.paste(pic,(i%4*240,i//4*180))
    m.meshes[j]=empty
    delta=np.abs(np.asarray(pic).astype(int)-np.asarray(crop()).astype(int)).max(2)
    m.meshes[j]=(tex,uv,ind)
    if delta.max()>0:diff.append((ms,int((delta>0).sum()),int(delta.max())))
board.save(out/'elbows.png')
print(samples,len(diff),diff[:3],diff[-3:])
assert samples==64 and not diff
