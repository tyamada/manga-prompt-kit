from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v178'
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from verify_v166 import previous as v
base,work,cubism=map(Path,sys.argv[1:])
runtime=out/'runtime'
preview=out/'preview'
shutil.copytree(old/'runtime',runtime,dirs_exist_ok=True,ignore=shutil.ignore_patterns(old.name+'*'))
model=v.read(old/'runtime'/(old.name+'.model3.json'))
refs=model['FileReferences']
refs['Moc']=out.name+'.moc3'
textures=sorted(work.glob('texture_*.png'),key=lambda p:int(p.stem.split('_')[1]))
refs['Textures']=[p.name for p in textures]
for name in [refs['Moc'],*refs['Textures']]:
    shutil.copy2(work/name,runtime/name)
v.write(runtime/(out.name+'.model3.json'),model)
vt=v.read(old/'runtime'/(old.name+'.vtube.json'))
vt['Name']=vt['Name'].replace('v178','v179')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[3,39,42,70,75,77]
params={n:'ParamNagiBowArt'+str(n) for n in shared}
shift={n:'ParamNagiShiftArt'+str(n) for n in [3,31,34,71,77,94,96,99]}
path=runtime/'motions/ContinuityCheck.motion3.json'
m=v.read(path)
clean=next(c for c in m['Curves'] if c['Id']=='ParamNagiTurnClean')
assert clean['Segments'][-3:]==[0,566/30,0] or abs(clean['Segments'][-2]-566/30)<1e-5
clean['Segments'][-3:]=[2,504/30,1,0,566/30,1]
m['Meta']['TotalSegmentCount']+=1
m['Meta']['TotalPointCount']+=1
assert (runtime/refs['Moc']).stat().st_size < 100*1024*1024
v.write(path,m)
for key in vt['Hotkeys']:
    if key.get('File'):assert (runtime/key['Folder']/key['File']).is_file()
assert (runtime/vt['FileReferences']['Model']).is_file()
for item in refs['Expressions']+sum(refs['Motions'].values(),[]):
    assert (runtime/item['File']).is_file()
scratch=work/'compare'
scratch.mkdir(exist_ok=True)
rows=v.schedule(runtime)
# The legacy schedule derives the last mouth check independently of the motion file.
for i,row in enumerate(rows):
    for c in m['Curves'][-2:]+[clean]:
        row[c['Id']]=v.previous.preview_runtime.sample(c,i/30)
    row.setdefault('ParamNagiTurnClean',0)
    row.setdefault('ParamNagiTurnOffset',0)
    row.setdefault('ParamNagiTurnArt',0)
    row.setdefault('ParamNagiShiftHands',0)
    row.setdefault('ParamNagiWaveEntry',0)
    row.setdefault('ParamNagiWaveLead',0)
    row.setdefault('ParamNagiWaveReturn',0)
    for i in [9,46,49,52,55,84,87]:row.setdefault('ParamNagiExplainArt'+str(i),0)
    row.setdefault('ParamNagiExplainSettle',0)
    for param in [*params.values(),*shift.values()]:row.setdefault(param,0)
rows=[dict(sorted(row.items())) for row in rows]
assert all(list(row)==list(rows[0]) for row in rows)
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveEntry']]==[19]
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveLead']]==[16,17,18]
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveReturn']]==[93,94,95]
for n,p in params.items():
    assert [i for i,r in enumerate(rows) if r[p]]==([197+n] if n!=70 else [])+[198+n,199+n]
for n,param in shift.items():
    assert [i for i,r in enumerate(rows) if r[param]]==[286+n,287+n]+([288+n] if n!=77 else [])
assert all(abs(r['ParamNagiTurnArt']-(i-398 if 398<=i<=494 else 0))<.0001 for i,r in enumerate(rows))
a=v.load_frames(base/'compare/continuity-v178.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v179')
def exact_bounds(a,b):
    result={}
    for i in range(len(a)):
        y,x=np.where(np.any(a[i]!=b[i],axis=2))
        if len(x):result[i]=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
    return result
changes=exact_bounds(a,b)
print(len(changes),list(changes)[:10],flush=True)
for key in ('ParamNagiMouthArt','ParamNagiBlinkArt'):
    assert all(abs(r[key]-max(i-504,0))<1e-4 for i,r in enumerate(rows))
for p in (old/'runtime/motions').glob('*.json'):
    if p.name!=path.name:assert (runtime/'motions'/p.name).read_bytes()==p.read_bytes()
    else:
        assert [c for c in v.read(p)['Curves'] if c['Id']!='ParamNagiTurnClean']==[c for c in m['Curves'] if c!=clean]
assert all(r['ParamNagiTurnClean']==int(398<=i<=494 or i>=504) for i,r in enumerate(rows))
assert set(changes)==set(range(504,567))
eyes=[]
lips=[]
for n in range(63):
    y,x=np.where(np.any(a[n+504]!=b[n+504],axis=2))
    if ((y>=133)&(y<151)).any():eyes.append(n)
    if (y>=155).any():lips.append(n)
    assert np.all(((x>=284)&(x<=361)&(y>=108)&(y<=153))|((x>=305)&(x<=340)&(y>=155)&(y<=190))),n
print('eye frames',eyes,'lip frames',lips)
assert eyes==[14]
assert lips==list(range(25,40))+list(range(46,51))
assert all(np.array_equal(b[532],b[i]) for i in range(532,541))
assert all(np.array_equal(b[504],b[i]) for i in range(557,567))
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    mouth_frames=63,eye_frames=eyes,lip_frames=lips,brow_frames=63,hold_exact=True,idle_return_exact=True,unchanged_frames_pixel_identical=True))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:
    assert z.testzip() is None
    for p in runtime.rglob('*'):
        if p.is_file():assert z.read((Path(out.name)/p.relative_to(runtime)).as_posix())==p.read_bytes()
print('Verified',len(textures),'atlases and',len(rows),'frames')
