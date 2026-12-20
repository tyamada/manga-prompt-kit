from pathlib import Path
import sys,json,subprocess as sp,numpy as np,uuid,shutil,csv
from zipfile import ZipFile,ZIP_DEFLATED
w,cub=map(lambda x: Path(x).resolve(),sys.argv[1:3])
d=Path(__file__).resolve().parents[1]
p=d/'preview'/'face-rig'
p.mkdir(exist_ok=True)
old=d.parent/'nagi-fullbody-new-art-v3-tracking-v195'
base=old/'runtime'
run=d/'runtime'
def read(f):return json.loads(f.read_text('utf-8-sig'))
def write(f,v):f.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
java=[str(cub/'jre/bin/java.exe'),'-Xmx3g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar')]
def package():
    shutil.copytree(base,run,dirs_exist_ok=True,ignore=shutil.ignore_patterns(old.name+'*'))
    model=read(next(base.glob('*.model3.json')))
    refs=model['FileReferences']
    refs['Moc']=d.name+'.moc3'
    shutil.copy2(w/refs['Moc'],run/refs['Moc'])
    write(run/(d.name+'.model3.json'),model)
    vt=read(next(base.glob('*.vtube.json')))
    vt['Name']='瀬尾凪 フェーズ3 v1'
    vt['ModelID']=uuid.uuid5(uuid.NAMESPACE_DNS,d.name).hex
    for k in vt['Hotkeys']:
        k['HotkeyID']=uuid.uuid5(uuid.NAMESPACE_DNS,d.name+k['HotkeyID']).hex
    vt['FileReferences']['Model']=d.name+'.model3.json'
    write(run/(d.name+'.vtube.json'),vt)
    for f in [refs['Moc'],*refs['Textures'],*[e['File'] for e in refs['Expressions']],
              *[m['File'] for group in refs['Motions'].values() for m in group]]:
        assert (run/f).is_file(),f
    for k in vt['Hotkeys']:
        if k['File']:
            assert any((run/sub/k['File']).is_file() for sub in ('motions','expressions'))
    with ZipFile(d/(d.name+'-VTS.zip'),'w',ZIP_DEFLATED) as z:
        for f in sorted(run.rglob('*')):
            if f.is_file():z.write(f,d.name+'/'+f.relative_to(run).as_posix())
    with ZipFile(d/(d.name+'-VTS.zip')) as z:
        assert z.testzip() is None
def render(root,attrs,samples,label):
    path=w/(label+'.csv')
    np.savetxt(path,samples,delimiter=',',fmt='%.9g')
    refs=read(next(root.glob('*.model3.json')))['FileReferences']
    tex=','.join(str(root/t) for t in refs['Textures'])
    proc=sp.Popen(java+['RenderComparison',str(root/refs['Moc']),tex,str(path),','.join(attrs)],stdout=sp.PIPE)
    for i in range(len(samples)):
        yield np.frombuffer(proc.stdout.read(960*640*3),np.uint8).reshape(960,640,3)
    assert proc.wait()==0
def continuity():
    curves=read(run/'motions/ContinuityCheck.motion3.json')['Curves']
    samples=[]
    times=np.arange(567)/30
    for c in curves:
        a=c['Segments']
        assert set(a[2::3])<={0,2}
        ts=np.array(a[::3]);vs=np.array(a[1::3])
        idx=np.searchsorted(ts,times+.00001,side='right')-1
        linear=np.interp(times,ts,vs)
        samples.append(np.where(np.array(a[2::3]+[2])[idx]==2,vs[idx],linear))
    data=np.array(samples).T
    attrs=[c['Id'] for c in curves]
    rows=[]
    for i,(a,b) in enumerate(zip(render(base,attrs,data,'c195'),render(run,attrs,data,'c1'),strict=True)):
        diff=np.abs(a.astype(np.int16)-b).max(2)
        rows.append([i,round(i/30,4),int((diff>0).sum()),int((diff>8).sum()),int(diff.max())])
    with (p/'continuity.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([['frame','sec','changed','over8','max_channel_delta'],*rows])
    print(len(rows),sorted(rows,key=lambda r:-r[3])[:5])
if __name__=='__main__':
    package()
    continuity()
