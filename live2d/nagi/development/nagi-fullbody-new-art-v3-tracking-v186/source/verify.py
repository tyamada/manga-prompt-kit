from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,uuid,shutil,csv
import numpy as np
dev=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
old=dev/'nagi-fullbody-new-art-v3-tracking-v185'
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
vt['Name']=vt['Name'].replace('v185','v186')
vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,out.name).hex
vt['FileReferences']['Model']=out.name+'.model3.json'
v.write(runtime/(out.name+'.vtube.json'),vt)
shared=[3,39,42,70,75,77]
params={n:'ParamNagiBowArt'+str(n) for n in shared}
shift={n:'ParamNagiShiftArt'+str(n) for n in [3,31,34,71,77,94,96,99]}

def curve(points):
    x,y=zip(*points)
    return np.convolve(np.interp(np.arange(97),x,y),[.0625,.25,.375,.25,.0625],'same').round(4)
src=old/'preview/face-audit/ears'
def records(file):
    with (src/file).open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
# The ear edges have a different spacing in the frontal paintings. Ease to the idle drawing.
ear=np.array([-float(r['差X']) for r in records('ears.csv')])
ear*=np.interp(np.arange(97),[0,4,8,38,42,46,56,60,84,89,96],[0,.28,.85,.85,.6,0,0,.8,.8,0,0])
ear=np.convolve(ear,[.15,.70,.15],'same')
ear[[0,96]]=0
cheek=curve([(0,0),(6,0),(10,6),(12,8),(14,6),(17,0),(32,0),(36,7),(39,5),(43,0),(55,0),(60,-9),(62,-6),(64,0),(80,0),(82,-5),(84,-10),(85,-10),(88,0),(96,0)])
slide=np.zeros(97)
slide[[3,4,14,15,16,17,34,35,42,54,55,56,90,91,92,93,94,95]]=[1,-1,-.8,-1.6,1.5,1,-1,-2,-1,1,-1.7,-1,-.5,.5,-.5,-1.4,1,1]
depth=curve([(0,0),(4,0),(9,3),(13,1),(18,4),(26,4),(31,4),(36,1),(46,1),(55,2),(59,1),(62,0),(85,0),(89,2),(94,0)])
depth[62:86]=0
shape=curve([(0,0),(6,0),(10,5),(15,2),(23,4),(32,3),(38,6),(41,3),(43,0),(52,0),(56,4),(59,2),(62,0),(85,0),(89,5),(93,0)])
shape[42:45]=[-2,-1,0]
shape[62:86]=0
drop=curve([(0,0),(3,0),(9,2),(27,2),(42,1),(53,1),(62,2),(67,1),(71,3),(74,3),(79,1),(88,1),(91,2),(95,0)])
lip=curve([(0,0),(3,-2),(6,-1),(10,0),(46,0),(50,-2),(54,0),(88,0),(91,-1),(93,-3),(94,-3),(96,0)])
lip[90:]=[-.5,-.5,-1,-2.6,-3,-1.5,0]
for values in (lip,drop,slide,shape,depth,ear,cheek):values[0]=values[-1]=0
ear[12:36]*=1.18
ear[17:33]+=2
ear[57:65]=[-1,-4,-7,-6,-14,-17,-21,-23]
ear[65:69]=[-23,-21,-18,-16]
ear[78:84]-=4
ear[89:96]=[0,0,0,-3,-2,-1,0]
cheek[10:15]+=4
cheek[33:40]+=[1,3,5,5,4,3,1]
cheek[59:63]-=[2,5,2,1]
cheek[82:87]-=[2,3,4,4,2]
slide[14:18]=[-.3,-.3,.3,.3]
slide[18:32]-=2.5
slide[34:37]=[-2,-3,-1]
slide[54:57]=[0,-.9,-.3]
shape[55]+=2.5
slide[80:85]=[.5,.6,1,1.5,1.2]
slide[89:96]=[-1,.7,.4,.5,-4,1,1]
depth[90:94]=[3,3,2,1]
shape[91:94]=[6,6,5]
lip[91:96]=[-.7,-1.8,-3.5,-3.5,-2.7]
drop[90:96]=[1.4,1.4,2,2,1.6,.7]
ear[12]-=2
ear[60:64]=[-8,-13,-17,-23]
ear[64]=-24
ear[67:71]=[-16,-15,-13,-12]
ear[75:79]=[-12,-13,-14,-16]
ear[84:88]=[-15,-10,-5,-1]
ear[91:94]=[0,-6,-4]
shape[91]=2
shape[54:57]=[1,7,4]
lip[60]-=1.4
for n,dx in {13:-3,14:-1,15:-.3,16:1,17:1,18:2,19:1,20:-1,30:.5,31:3,32:-.5,33:-1,34:-1,35:-2,37:2,38:1,62:.5,63:.25,81:-.25,83:-1,84:-.5,91:.5,92:.5,93:4,94:.5}.items():slide[n]+=dx
depth[14:17]-=[1,1,1]
depth[32:35]-=[1,1,1]
slide[14]+=1.3
slide[34]+=1
slide[63]+=.5
cheek[81]+=1.5
ear[63]=-19.5
ear[92]=-4.5
ear[93]=-2.5
ear[93]=-4
slide[94]=1
depth[55]-=1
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
    rest=byid['ParamNagiRestEdge']['Segments']
    for i in range(1,len(rest),3):
        if abs(rest[i-1]*30-start-95)<1e-4:rest[i]=.89
    for prop,vals in [('EarTravel',ear),('CheekTravel',cheek)]:
        add('ParamNagi'+prop,dict(enumerate(vals.tolist())))
    for prop,vals,lo,hi in [('LipTurn',lip,-20,12),('ChinSlide',slide,-24,24),('LipDrop',drop,0,9),('JawDepth',depth,0,14),('JawShape',shape,0,22)]:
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
    for c in [c for c in m['Curves'] if c['Id'] in ('ParamNagiMouthArt','ParamNagiBlinkArt','ParamNagiTurnClean','ParamNagiTurnOffset','ParamNagiContour','ParamNagiRestEdge','ParamNagiRightCheek','ParamNagiLevelL','ParamNagiLevelR','ParamNagiNoseOn','ParamNagiNoseX','ParamNagiNoseBase','ParamNagiNoseWidth','ParamNagiLipTurn','ParamNagiTurnLead','ParamNagiJawDepth','ParamNagiJawShape','ParamNagiLipDrop','ParamNagiChinSlide','ParamNagiEarTravel','ParamNagiCheekTravel')]:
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
a=v.load_frames(base/'compare/continuity-v185.rgb')
render=v.previous.preview_runtime.render
b=render(runtime,rows,scratch,work,cubism,'continuity-v186')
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
            if version=='v186' and not key.startswith('ParamNagiLevel'):assert abs(val-rows[398+f][key])<1e-4,(f,key,val,rows[398+f][key])
        inputs.append(v.previous.row(ParamNagiBowEyeClose=0,**attrs))
    return render(folder,inputs,scratch,work,cubism,'turn-'+version)
before=solo(old/'runtime','v185')
after=solo(runtime,'v186')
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
