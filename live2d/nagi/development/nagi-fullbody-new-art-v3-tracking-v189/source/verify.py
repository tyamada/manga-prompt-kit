from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v188'
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from verify_v166 import previous as v
base,work,cubism=map(Path,sys.argv[1:4])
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
vt['Name']=vt['Name'].replace('v188','v189')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[3,39,42,70,75,77]
params={n:'ParamNagiBowArt'+str(n) for n in shared}
shift={n:'ParamNagiShiftArt'+str(n) for n in [3,31,34,71,77,94,96,99]}

for name,start in [('TurnCheck',0),('ContinuityCheck',398)]:
    path=runtime/'motions'/(name+'.motion3.json')
    m=v.read(path)
    byid={c['Id']:c for c in m['Curves']}
    # Local perimeter, followed by a gradual blend into the front plate.
    def adjust(prop,values,relative=False):
        keys=byid['ParamNagi'+prop]['Segments']
        for i in range(1,len(keys),3):
            n=round(keys[i-1]*30)-start
            if n in values:keys[i]=values[n]+(keys[i] if relative else 0)
    adjust('ChinSlide',{66:-.25,92:-1,93:1,94:1,95:1},True)
    adjust('JawShape',{92:9,93:3,94:6,95:6})
    adjust('RestEdge',{92:.40,93:.57,94:.80,95:.86})
    adjust('CheekTravel',{77:1.5},True)
    adjust('JawShape',{78:4,79:4},True)
    adjust('ChinSlide',{78:-2,79:-2},True)
    adjust('SideJaw',{78:2,79:4},True)
    edge={63:0,64:0,65:7,66:5,67:0}
    seg=[0,0]
    for n,value in edge.items():seg.extend([0,(start+n)/30,value])
    seg.extend([0,m['Meta']['Duration'],0])
    byid['ParamNagiRightCheek']['Segments']=seg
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
    for c in [c for c in m['Curves'] if c['Id'] in ('ParamNagiMouthArt','ParamNagiBlinkArt','ParamNagiTurnClean','ParamNagiTurnOffset','ParamNagiContour','ParamNagiRestEdge','ParamNagiRightCheek','ParamNagiLevelL','ParamNagiLevelR','ParamNagiNoseOn','ParamNagiNoseX','ParamNagiNoseBase','ParamNagiNoseWidth','ParamNagiLipTurn','ParamNagiTurnLead','ParamNagiJawDepth','ParamNagiJawShape','ParamNagiLipDrop','ParamNagiChinSlide','ParamNagiEarTravel','ParamNagiCheekTravel','ParamNagiSideJaw','ParamNagiLidStyle')]:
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
import subprocess,io
def height(runtime_dir,samples,tag):
 path=scratch/(tag+'-samples.csv')
 with path.open('w',newline='',encoding='ascii') as f:
    wr=csv.writer(f);wr.writerow(samples[0]);wr.writerows(r.values() for r in samples)
 cmd=[str(cubism/'jre/bin/java.exe'),'-Djava.library.path='+str(cubism/'dll64'),'-cp',str(work)+';'+str(cubism/'lib/Live2DCubismCore.jar'),'IrisHeight',str(next(runtime_dir.glob('*.moc3'))),str(path),'Turn']
 return np.loadtxt(io.BytesIO(subprocess.check_output(cmd)),delimiter=',')
result=[]
for kind in ['turn','continuity']:
 pairs=[]
 for folder in (old/'runtime',runtime):
    if kind=='turn':
        motion=v.read(folder/'motions/TurnCheck.motion3.json')
        inputs=[v.previous.row(ParamNagiBowEyeClose=0,**{c['Id']:v.previous.preview_runtime.sample(c,n/30) for c in motion['Curves']}) for n in range(97)]
    else:
        inputs=rows[398:495]
    pairs.append(height(folder,inputs,kind+folder.parent.name[-3:]))
 opened=np.array([r['ParamEyeLOpen'] for r in inputs])
 delta=np.abs(pairs[0]-pairs[1])
 print(kind,'iris mesh Y max difference, fully open',delta[opened==1].max(),'all',delta.max(),flush=True)
 for n in range(97):result.append([kind,n,round(n/30,3),opened[n],*np.round(np.r_[pairs[0][n],pairs[1][n],delta[n]],5)])
with (preview/'iris.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow(['映像','F','秒','開眼量','v188左Y','v188右Y','v189左Y','v189右Y','左差絶対値','右差絶対値'])
 wr.writerows(result)
if '--quick' in sys.argv:
    v.previous.preview_runtime.render(runtime,rows[398:495],scratch,work,cubism,'trial')
    sys.exit()
a=v.load_frames(base/'compare/continuity-v188.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v189')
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
            if version=='v189' and not key.startswith('ParamNagiLevel'):assert abs(val-rows[398+f][key])<1e-4,(f,key,val,rows[398+f][key])
        inputs.append(v.previous.row(ParamNagiBowEyeClose=0,**attrs))
    return render(folder,inputs,scratch,work,cubism,'turn-'+version)
before=solo(old/'runtime','v188')
after=solo(runtime,'v189')
standalone=exact_bounds(before,after)
print('solo',len(standalone),'extra',list(set(changes)-set(range(398,498)))[:8],flush=True)
assert np.array_equal(after[0],after[-1])
other=[]
for x,y,index in [(a,b,list(range(398))+list(range(498,567)))]:
    for i in index:
        delta=np.abs(x[i].astype(np.int16)-y[i]).max(axis=2)
        other.append([int((delta>0).sum()),int((delta>2).sum()),int(delta.max())])
noise=np.max(other,axis=0).tolist()
print('other frames: changed pixels, >2, peak',noise,flush=True)
assert noise[0]<=24 and noise[1]<=6
assert all(p[3]<290 and p[1]>=45 for p in list(changes.values())+list(standalone.values()))
assert len(standalone)>70
# At the crown, the shared plate interpolation should only contribute small raster differences.
for x,y in [(a[398:495],b[398:495]),(before,after)]:
    assert np.abs(x[:,:105].astype(np.int16)-y[:,:105]).max()<=8
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    standalone_frames=len(after),standalone_changes=standalone,idle_return_exact=True,
    unchanged_rows=[[0,44],[290,959]],outside_turn_max_changed_pixels_gt0_gt2_peak=noise))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:
    assert z.testzip() is None
    for p in runtime.rglob('*'):
        if p.is_file():assert z.read((Path(out.name)/p.relative_to(runtime)).as_posix())==p.read_bytes()
print('Verified',len(textures),'atlases and',len(rows),'frames')
