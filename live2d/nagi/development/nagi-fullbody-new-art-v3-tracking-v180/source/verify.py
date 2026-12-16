from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v179'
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
vt['Name']=vt['Name'].replace('v179','v180')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[3,39,42,70,75,77]
params={n:'ParamNagiBowArt'+str(n) for n in shared}
shift={n:'ParamNagiShiftArt'+str(n) for n in [3,31,34,71,77,94,96,99]}
# Displacements in the 640 x 768 review view, in local 30 fps frames.
correction={45:0,46:.7,47:1.8,48:3.6,49:5.6,50:7.2,51:7.3,52:6.5,53:5.6,54:5.3,55:4.9,56:5.3,57:5.5,58:6.6,59:7.1,60:7.5,61:4.5,62:.5,63:-.6,64:-4,65:-7.7,66:-4.2,67:-1,68:0,
            76:0,77:-.8,78:-2,79:-3.5,80:-3,81:-3.2,82:2,83:4,84:4,85:2.6,86:2.1,87:1.9,88:1.8,89:1.9,90:2.2,91:2.5,92:3.6,93:4.8,94:5,95:2.4,96:0}
extra={46:0,47:.45,48:1.1,49:1.95,50:2.55,51:1.85,52:1.45,53:1.05,54:1,55:1.15,56:1.45,57:1.3,58:.65,59:0,60:-.25,61:0,62:0,63:0,64:0,65:0,66:0,67:0,68:0,
       76:0,82:0,83:0,84:-1,85:0,86:.25,88:.8,90:1.45,91:1.7,92:2.1,93:2.6,94:2.85,95:1.4,96:0}
sample=v.previous.preview_runtime.sample
for name,start in [('TurnCheck',0),('ContinuityCheck',398)]:
    path=runtime/'motions'/(name+'.motion3.json')
    m=v.read(path)
    byid={c['Id']:c for c in m['Curves']}
    yaw=byid['ParamAngleX']['Segments']
    j=(start+84)*3
    assert abs(yaw[j+1]-8.008164)<.0001
    yaw[j+1]=8.32
    if start:
        for side in 'LR':
            eye=byid['ParamEye'+side+'Open']['Segments']
            assert abs(eye[(start+49)*3+1]-.103516)<.0001
            eye[(start+49)*3+1]=.30
        # Gaze in the narrated check differs from the isolated turn.
        for f,gain in enumerate([.2,.45,.7,.9,1,1,1,1,1,1,1,.95,.8,.6,.4,.22,.08],48):
            for axis,gazeDelta in [('X',.21),('Y',.54)]:
                gaze=byid['ParamEyeBall'+axis]['Segments']
                at=(start+f)*3+1
                gaze[at]=round(gaze[at]+gain*gazeDelta,6)
    def curve(values):
        segments=[0,0]
        for f,x in values.items():segments.extend([0,(start+f)/30,round(x,6)])
        if start:segments.extend([0,m['Meta']['Duration'],0])
        return segments
    offset=byid['ParamNagiTurnOffset']
    adjust=curve(extra)
    keys={f:sample(offset,(start+f)/30)+sample({'Segments':adjust},(start+f)/30) for f in range(45,97)}
    assert max(map(abs,keys.values()))<=8
    offset['Segments']=curve(keys)
    m['Curves'].append(dict(Target='Parameter',Id='ParamNagiContour',Segments=curve(correction)))
    m['Meta']['CurveCount']=len(m['Curves'])
    m['Meta']['TotalSegmentCount']=sum((len(c['Segments'])-2)//3 for c in m['Curves'])
    m['Meta']['TotalPointCount']=m['Meta']['TotalSegmentCount']+len(m['Curves'])
    v.write(path,m)
assert (runtime/refs['Moc']).stat().st_size<100*1024*1024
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
    for c in [c for c in m['Curves'] if c['Id'] in ('ParamNagiMouthArt','ParamNagiBlinkArt','ParamNagiTurnClean','ParamNagiTurnOffset','ParamNagiContour')]:
        row[c['Id']]=v.previous.preview_runtime.sample(c,i/30)
    # Keep the baseline evaluator's full precision for unmodified blink samples.
    if 446<=i<=462:
        for key in ['ParamEyeBallX','ParamEyeBallY']:row[key]=byid[key]['Segments'][i*3+1]
    if i==447:
        for side in 'LR':
            key='ParamEye'+side+'Open'
            row[key]=byid[key]['Segments'][i*3+1]
    if i==482:row['ParamAngleX']=byid['ParamAngleX']['Segments'][i*3+1]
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
a=v.load_frames(base/'compare/continuity-v179.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v180')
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
assert all((runtime/'motions'/p.name).read_bytes()==p.read_bytes() for p in (old/'runtime/motions').glob('*.json') if p.name not in ('TurnCheck.motion3.json','ContinuityCheck.motion3.json'))
def solo(folder,version):
    motion=v.read(folder/'motions/TurnCheck.motion3.json')
    inputs=[]
    for f in range(97):
        attrs={c['Id']:v.previous.preview_runtime.sample(c,f/30) for c in motion['Curves']}
        for key,val in attrs.items():
            if version=='v180':assert abs(val-rows[398+f][key])<1e-4,(f,key,val,rows[398+f][key])
        inputs.append(v.previous.row(ParamNagiBowEyeClose=0,**attrs))
    return render(folder,inputs,scratch,work,cubism,'turn-'+version)
before=solo(old/'runtime','v179')
after=solo(runtime,'v180')
standalone=exact_bounds(before,after)
assert set(standalone)<=set(range(46,96))
assert np.array_equal(after[0],after[-1])
assert set(changes)<=set(range(398,495)),list(changes)[:10]
for x,y,changed in [(a,b,changes),(before,after,standalone)]:
    for i in range(len(x)):
        if i not in changed:assert np.array_equal(x[i],y[i]),i
        assert np.array_equal(x[i,242:],y[i,242:])
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    standalone_frames=len(after),standalone_changes=standalone,idle_return_exact=True,
    unchanged_frames_pixel_identical=True,unchanged_rows=[[242,959]]))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:
    assert z.testzip() is None
    for p in runtime.rglob('*'):
        if p.is_file():assert z.read((Path(out.name)/p.relative_to(runtime)).as_posix())==p.read_bytes()
print('Verified',len(textures),'atlases and',len(rows),'frames')
