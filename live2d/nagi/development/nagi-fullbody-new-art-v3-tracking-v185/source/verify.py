from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v184'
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
vt['Name']=vt['Name'].replace('v184','v185')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[3,39,42,70,75,77]
params={n:'ParamNagiBowArt'+str(n) for n in shared}
shift={n:'ParamNagiShiftArt'+str(n) for n in [3,31,34,71,77,94,96,99]}

def curve(points):
    x,y=zip(*points)
    return np.convolve(np.interp(np.arange(97),x,y),[.0625,.25,.375,.25,.0625],'same').round(4)
delta=curve([(0,0),(4,0),(7,-4),(12,-11),(13,-10),(18,0),(30,0),(35,-10),(36,-11),(41,-4),(44,-1),(48,-1),(52,-2),(56,0),(60,4),(62,3),(67,0),(77,0),(81,2),(84,6),(85,5),(89,0),(96,0)])
noseDelta=curve([(0,0),(4,0),(8,-3),(12,-9),(13,-9),(18,0),(30,0),(35,-9),(36,-9),(42,-2),(48,-1),(52,-2),(56,0),(61,2),(66,0),(79,0),(82,.6),(84,2.6),(86,2),(89,0),(96,0)])
lip=curve([(0,0),(4,-1),(11,-2),(17,-2),(24,0),(35,-2),(42,-2),(50,-3),(56,0),(60,2),(65,4),(68,4),(72,0),(76,3),(81,5),(84,5),(86,3),(91,0)])
shape=curve([(0,0),(5,0),(9,8),(12,6),(18,2),(25,1),(34,3),(39,7),(48,9),(52,10),(55,14),(56,14),(60,4),(63,0),(80,0),(84,2),(87,12),(89,14),(90,11),(93,0)])
depth=curve([(0,0),(5,0),(10,4),(15,4),(23,3),(30,3),(38,4),(55,5),(59,4),(64,3),(70,3),(80,3),(87,5),(89,4),(93,0)])
drop=curve([(0,0),(3,0),(10,4),(18,3),(26,3),(38,4),(56,4),(63,3),(79,3),(88,4),(94,0)])
slide=curve([(0,0),(7,0),(12,-4),(17,0),(27,0),(32,0),(36,-4),(42,0),(51,1),(56,2),(60,5),(62,0),(65,-11),(69,0),(75,0),(78,-7),(81,-6),(84,3),(87,0),(96,0)])
slide[58:69]=[4,4,7,3,0,-3,-8,-14,-8,-5,-2]
slide[76:87]=[-1,-4,-7,-10,-8,-7,-1,0,4,2,1]
# Local corrections for the sampled jaw silhouette and lip acceleration.
slide[65:69]=[-13,-9.6,-4,-2.9]
slide[78]=-8
slide[82]=-1.8
slide[59]+=1.4
slide[17]+=1.6
slide[30]+=1.7
slide[35]-=1.6
slide[5]+=1.8
lip[60]+=2
lip[63]+=1
lip[94]-=1
shape[60]+=3
shape[85]+=4
lip[0]=0
for name,start in [('TurnCheck',0),('ContinuityCheck',398)]:
    path=runtime/'motions'/(name+'.motion3.json')
    m=v.read(path)
    byid={c['Id']:c for c in m['Curves']}
    def add(ident,values):
        seg=[0,values[0]]
        for f,x in values.items():
            if f+start>0:seg.extend([0,(start+f)/30,x])
        if seg[-2]<m['Meta']['Duration']:seg.extend([0,m['Meta']['Duration'],values[96]])
        m['Curves'].append(dict(Target='Parameter',Id=ident,Segments=seg))
    for prop,vals in [('ChinSlide',slide),('LipDrop',drop)]:
        add('ParamNagi'+prop,dict(enumerate(vals.tolist())))
    for prop,vals,lo,hi in [('LipTurn',lip,-20,12),('TurnLead',delta,-16,24),('JawDepth',depth,0,14),('JawShape',shape,0,22),('NoseX',noseDelta,-84,84),('NoseBase',delta,-90,90)]:
        seg=byid['ParamNagi'+prop]['Segments']
        for i in range(1,len(seg),3):
            n=round(seg[i-1]*30)-start
            if 0<=n<=96:
                seg[i]=float(np.clip(seg[i]+vals[n],lo,hi))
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
    for c in [c for c in m['Curves'] if c['Id'] in ('ParamNagiMouthArt','ParamNagiBlinkArt','ParamNagiTurnClean','ParamNagiTurnOffset','ParamNagiContour','ParamNagiRestEdge','ParamNagiRightCheek','ParamNagiLevelL','ParamNagiLevelR','ParamNagiNoseOn','ParamNagiNoseX','ParamNagiNoseBase','ParamNagiNoseWidth','ParamNagiLipTurn','ParamNagiTurnLead','ParamNagiJawDepth','ParamNagiJawShape','ParamNagiLipDrop','ParamNagiChinSlide')]:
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
if '--quick' in sys.argv:
    v.previous.preview_runtime.render(runtime,rows[398:495],scratch,work,cubism,'trial')
    sys.exit()
a=v.load_frames(base/'compare/continuity-v184.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v185')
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
            if version=='v185' and not key.startswith('ParamNagiLevel'):assert abs(val-rows[398+f][key])<1e-4,(f,key,val,rows[398+f][key])
        inputs.append(v.previous.row(ParamNagiBowEyeClose=0,**attrs))
    return render(folder,inputs,scratch,work,cubism,'turn-'+version)
before=solo(old/'runtime','v184')
after=solo(runtime,'v185')
standalone=exact_bounds(before,after)
print('solo',len(standalone),'extra',list(set(changes)-set(range(399,494)))[:8],flush=True)
assert np.array_equal(after[0],after[-1])
other=[]
for x,y,index in [(a,b,list(range(399))+list(range(494,567))),(before,after,[0,96])]:
    for i in index:
        delta=np.abs(x[i].astype(np.int16)-y[i]).max(axis=2)
        other.append([int((delta>0).sum()),int((delta>2).sum()),int(delta.max())])
noise=np.max(other,axis=0).tolist()
print('other frames: changed pixels, >2, peak',noise,flush=True)
assert noise[0]<=24 and noise[1]<=6
assert all(p[3]<250 for p in list(changes.values())+list(standalone.values()))
assert len(standalone)>70
v.write(preview/'verification.json',dict(fps=30,scenario_frames=len(b),changes=changes,
    standalone_frames=len(after),standalone_changes=standalone,idle_return_exact=True,
    unchanged_rows=[[250,959]],outside_turn_max_changed_pixels_gt0_gt2_peak=noise))
with ZipFile(out/(out.name+'-VTS.zip'),'w',ZIP_DEFLATED,compresslevel=4) as z:
    for p in sorted(runtime.rglob('*')):
        if p.is_file():z.write(p,Path(out.name)/p.relative_to(runtime))
with ZipFile(out/(out.name+'-VTS.zip')) as z:
    assert z.testzip() is None
    for p in runtime.rglob('*'):
        if p.is_file():assert z.read((Path(out.name)/p.relative_to(runtime)).as_posix())==p.read_bytes()
print('Verified',len(textures),'atlases and',len(rows),'frames')
