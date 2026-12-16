from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,subprocess
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v166'
sys.path.insert(0,str(old/'source'))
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
vt['Name']=vt['Name'].replace('v166','v167')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
param='ParamNagiWaveEntry'
for name,f in [('wave',4),('ContinuityCheck',19)]:
    path=runtime/'motions'/(name+'.motion3.json')
    m=v.read(path)
    segments=[0,0,2,f/30,1,2,(f+1)/30,0,2,m['Meta']['Duration'],0]
    m['Curves'].append(dict(Target='Parameter',Id=param,Segments=segments))
    for key,n in [('CurveCount',1),('TotalSegmentCount',3),('TotalPointCount',4)]:
        m['Meta'][key]+=n
    v.write(path,m)
for item in refs['Expressions']+sum(refs['Motions'].values(),[]):
    assert (runtime/item['File']).is_file()
scratch=work/'compare'
scratch.mkdir(exist_ok=True)
rows=v.schedule(runtime)
for row in rows:row.setdefault(param,0)
assert [i for i,r in enumerate(rows) if r[param]]==[19]
a=v.load_frames(base/'compare/continuity-v166.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v167')
changes=v.bounds(a,b)
print(len(changes),list(changes)[:10],flush=True)
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes))
assert set(map(int,changes))=={19}|{i for i,r in enumerate(rows) if int(r['ParamNagiTrackingFrame']) in [*range(11,19),*range(25,32),*range(34,41),*range(42,52),*range(59,68)]}
assert np.array_equal(a[:,600:],b[:,600:]) and np.array_equal(a[:,:190],b[:,:190])
assert np.array_equal(a[:,:,285:],b[:,:,285:])
# Check the actual standalone motion and its idle return without facial inputs.
def wave(folder,version):
    motion=v.read(folder/'motions/wave.motion3.json')
    inputs=[]
    for f in range(round(motion['Meta']['Duration']*30)+1):
        attrs={c['Id']:v.previous.preview_runtime.sample(c,f/30) for c in motion['Curves']}
        inputs.append(v.previous.row(ParamNagiBowEyeClose=0,**attrs))
    return render(folder,inputs,scratch,work,cubism,'wave-'+version)

before=wave(old/'runtime','v166')
after=wave(runtime,'v167')
standalone=v.bounds(before,after)
assert set(standalone)=={f-15 for f in changes}
assert np.array_equal(after[0],after[-1])
assert all(np.array_equal(a[i],b[i]) for i in range(len(b)) if i not in changes)
assert all(np.array_equal(before[i],after[i]) for i in range(len(after)) if i not in standalone)
assert np.array_equal(before[:,600:],after[:,600:])
assert np.array_equal(before[:,:190],after[:,:190])
assert np.array_equal(before[:,:,285:],after[:,:,285:])
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    standalone_frames=len(after),standalone_changes=standalone,idle_return_exact=True,
    unchanged_frames_pixel_identical=True,feet_and_face_identical=True))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:assert z.testzip() is None
print('Verified',len(textures),'atlases and',len(rows),'frames')
