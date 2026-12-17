from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v169'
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
vt['Name']=vt['Name'].replace('v169','v170')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[9,46,49,52,55,84,87]
params={n:'ParamNagiExplainArt'+str(n) for n in shared}
for name,offset in [('explain',-6),('ContinuityCheck',99)]:
    path=runtime/'motions'/(name+'.motion3.json')
    m=v.read(path)
    for n,param in params.items():
        f=n+offset
        segments=[0,0,2,(f-1)/30,.5,2,f/30,1,2,(f+1)/30,.5,2,(f+2)/30,0]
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
    for param in params.values():row.setdefault(param,0)
rows=[dict(sorted(row.items())) for row in rows]
assert all(list(row)==list(rows[0]) for row in rows)
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveEntry']]==[19]
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveLead']]==[16,17,18]
assert [i for i,r in enumerate(rows) if r['ParamNagiWaveReturn']]==[93,94,95]
for n,p in params.items():
    assert [i for i,r in enumerate(rows) if r[p]]==[98+n,99+n,100+n]
a=v.load_frames(base/'compare/continuity-v169.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v170')
changes=v.bounds(a,b)
print(len(changes),list(changes)[:10],flush=True)
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes))
edits=list(csv.DictReader((preview/'texture-edits.csv').read_text().splitlines()))
ids={int(e['selector']) for e in edits if int(e['selector']) not in (0,104)}
centres=[n+99 for n in [9,12,14,17,23,36,40,46,49,52,55,57,60,63,66,72,75,78,81,84,87]]
assert len({e['art_ms'] for e in edits})==21 and all(int(e['changed_texels'])>0 for e in edits)
assert set(changes)=={n+j for n in shared for j in (98,99,100)}|{i for i,r in enumerate(rows) if int(r['ParamNagiTrackingFrame']) in ids}
assert set(centres)<=set(changes)
for f in centres:
    ms=str(round((f-99)*1000/30))
    assert any(e['art_ms']==ms and int(e['selector'])==rows[f]['ParamNagiTrackingFrame'] for e in edits)
assert all(np.array_equal(a[i],b[i]) for i in (0,15,19,92,96))
assert all((runtime/'motions'/p.name).read_bytes()==p.read_bytes() for p in (old/'runtime/motions').glob('*.json') if p.name not in ('explain.motion3.json','ContinuityCheck.motion3.json'))
assert np.array_equal(a[:,600:],b[:,600:]) and np.array_equal(a[:,:180],b[:,:180])
assert np.array_equal(a[:,:,285:],b[:,:,285:])
# Check the actual standalone motion and its idle return without facial inputs.
def explain(folder,version):
    motion=v.read(folder/'motions/explain.motion3.json')
    inputs=[]
    for f in range(round(motion['Meta']['Duration']*30)+1):
        attrs={c['Id']:v.previous.preview_runtime.sample(c,f/30) for c in motion['Curves']}
        inputs.append(v.previous.row(ParamNagiBowEyeClose=0,**attrs))
    return render(folder,inputs,scratch,work,cubism,'explain-'+version)

before=explain(old/'runtime','v169')
after=explain(runtime,'v170')
standalone=v.bounds(before,after)
assert set(standalone)=={f-105 for f in changes}
assert np.array_equal(after[0],after[-1])
assert all(np.array_equal(a[i],b[i]) for i in range(len(b)) if i not in changes)
assert all(np.array_equal(before[i],after[i]) for i in range(len(after)) if i not in standalone)
assert np.array_equal(before[:,600:],after[:,600:])
assert np.array_equal(before[:,:180],after[:,:180])
assert np.array_equal(before[:,:,285:],after[:,:,285:])
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    video_frames=[f-99 for f in centres],reference_frames=centres,standalone_frames=len(after),standalone_changes=standalone,idle_return_exact=True,
    unchanged_frames_pixel_identical=True,feet_and_face_identical=True))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:assert z.testzip() is None
print('Verified',len(textures),'atlases and',len(rows),'frames')
