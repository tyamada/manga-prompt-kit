from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v171'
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
vt['Name']=vt['Name'].replace('v171','v172')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[3,39,42,70,75,77]
params={n:'ParamNagiBowArt'+str(n) for n in shared}
for name,offset in [('bow',0),('ContinuityCheck',198)]:
    path=runtime/'motions'/(name+'.motion3.json')
    m=v.read(path)
    for n,param in params.items():
        f=n+offset
        segments=[0,0,2,(f-1)/30,0 if n==70 else .5,2,f/30,1,2,(f+1)/30,.5,2,(f+2)/30,0]
        if m['Meta']['Duration']>(f+2)/30:
            segments.extend([2,m['Meta']['Duration'],0])
        count=(len(segments)-2)//3
        m['Curves'].append(dict(Target='Parameter',Id=param,Segments=segments))
        for key,num in [('CurveCount',1),('TotalSegmentCount',count),('TotalPointCount',count+1)]:
            m['Meta'][key]+=num
    v.write(path,m)
for item in refs['Expressions']+sum(refs['Motions'].values(),[]):
    assert (runtime/item['File']).is_file()
scratch=work/'compare'
scratch.mkdir(exist_ok=True)
rows=v.schedule(runtime)
for row in rows:
    row.setdefault('ParamNagiWaveEntry',0)
    row.setdefault('ParamNagiWaveLead',0)
    row.setdefault('ParamNagiWaveReturn',0)
    for i in [9,46,49,52,55,84,87]:row.setdefault('ParamNagiExplainArt'+str(i),0)
    row.setdefault('ParamNagiExplainSettle',0)
    for param in params.values():row.setdefault(param,0)
rows=[dict(sorted(row.items())) for row in rows]
assert all(list(row)==list(rows[0]) for row in rows)
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveEntry']]==[19]
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveLead']]==[16,17,18]
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveReturn']]==[93,94,95]
for n,p in params.items():
    assert [i for i,r in enumerate(rows) if r[p]]==([197+n] if n!=70 else [])+[198+n,199+n]
a=v.load_frames(base/'compare/continuity-v171.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v172')
changes=v.bounds(a,b)
print(len(changes),list(changes)[:10],flush=True)
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes))
edits=list(csv.DictReader((preview/'texture-edits.csv').read_text().splitlines()))
ids={int(e['selector']) for e in edits if int(e['selector']) not in (0,162)}
centres=[3,6,11,16,20,27,32,35,39,42,47,52,55,60,63,67,70,75,77]
assert {int(e['art_ms']) for e in edits}=={round(f*1000/30) for f in centres}
assert all(int(e['changed_texels'])>0 for e in edits)
expected={i for i,r in enumerate(rows) if int(r['ParamNagiTrackingFrame']) in ids or any(r[p] for p in params.values())}
assert set(changes)==expected and {198+i for i in centres}<=expected
assert min(expected)>198 and max(expected)<278
assert all((runtime/'motions'/p.name).read_bytes()==p.read_bytes() for p in (old/'runtime/motions').glob('*.json') if p.name not in ('bow.motion3.json','ContinuityCheck.motion3.json'))
def bow(folder,version):
    motion=v.read(folder/'motions/bow.motion3.json')
    inputs=[]
    for f in range(81):
        attrs={c['Id']:v.previous.preview_runtime.sample(c,f/30) for c in motion['Curves']}
        inputs.append(v.previous.row(**attrs))
    return render(folder,inputs,scratch,work,cubism,'bow-'+version)
before=bow(old/'runtime','v171')
after=bow(runtime,'v172')
standalone=v.bounds(before,after)
assert set(standalone)=={f-198 for f in changes}
assert np.array_equal(after[0],after[-1])
for x,y,changed in [(a,b,changes),(before,after,standalone)]:
    for i in range(len(x)):
        if i not in changed:assert np.array_equal(x[i],y[i])
        assert np.array_equal(x[i,580:],y[i,580:]) and np.array_equal(x[i,:235],y[i,:235])
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    video_frames=centres,standalone_frames=len(after),standalone_changes=standalone,idle_return_exact=True,
    unchanged_frames_pixel_identical=True,unchanged_rows=[[0,234],[580,959]]))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:
    assert z.testzip() is None
    for p in runtime.rglob('*'):
        if p.is_file():assert z.read((Path(out.name)/p.relative_to(runtime)).as_posix())==p.read_bytes()
print('Verified',len(textures),'atlases and',len(rows),'frames')
