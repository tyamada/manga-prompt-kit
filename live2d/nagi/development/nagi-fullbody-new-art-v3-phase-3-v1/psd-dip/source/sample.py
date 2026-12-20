from render import *
import json
root=Path(__file__).resolve().parents[1]
out=root/'preview'
run=root/'runtime'
poses=[]
for n,i in zip(['All','All','All','All','All','All','All'],[0,47,140,236,356,423,535]):
    m=max((run/'motions').glob('*.json'),key=lambda f:f.stat().st_size)
    curves=json.loads(m.read_text())['Curves']
    poses.append([c['Segments'][1+3*i] for c in curves])
a=render([c['Id'][5:] for c in curves],poses)
Image.fromarray(np.hstack([i[:,50:590] for i in a])).resize((1890,512)).save(out/'samples.png')
Image.fromarray(a[0]).save(out/'rest.png')
Image.fromarray(np.hstack([fr[175:475,80:505] for fr in a[[1,2,5]]])).save(out/'joints.png')
