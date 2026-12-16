from pathlib import Path
import sys,json,csv,inspect,textwrap,shutil
import numpy as np
from PIL import Image
src,adapter,out=map(Path,sys.argv[1:4])
base=Path(__file__).resolve().parent.parent
dev=adapter.parents[2]
rows=list(csv.DictReader((base/'full-model-art-review/frame-index.csv').open(encoding='utf-8-sig')))
names={r['id']:r['name'] for r in rows if r['category']=='motion'}
def references(n):
    refs={float(r['model_sec']):dev/r['reference'] for r in rows if r['id']==n}
    if n=='wave':
        for p in base.glob('wave-midpoints-v*/wave-*.png'):
            refs[round(float(np.interp(float(p.stem[5:]),[2.7,3.55,4.6,6.3,7.3],[.15,.43,.95,1.68,2.15])),7)]=p
    if n=='point':
        for r in json.loads((base/'point-intro-v55/metrics.json').read_text())[n]['records']:
            refs[r['time']]=base/'point-midpoints-v1'/r['file']
    if n=='introduction':
        for t,p in references('wave').items():
            if .15<=t<=2.15:refs[round(.18+t*2.55/2.46,7)]=p
        v=json.loads((base/'point-intro-v55/metrics.json').read_text())[n]
        for r in v['records']:refs[r['time']]=base/'point-midpoints-v1'/r['file']
        for t,p in zip(v['anchors'][1:-1],sorted((base/'point-midpoints-v1/references').glob('pose*'))):refs[round(t,7)]=p
    return dict(sorted(refs.items()))
if __name__=='__main__':
    sys.path.insert(0,str(adapter.parent))
    import check_core as core
    core.cv2.setNumThreads(1)
    # Same renderer as check_core, with transparent clear color for silhouette measurements.
    code=textwrap.dedent(inspect.getsource(core.Model.draw)).replace('(250,244,238)','(0,0,0,0)').replace('return frame.convert("RGB")','return frame')
    exec(code,vars(core))
    model=core.Model(src)
    for n in list(names)[int(sys.argv[4])::2]:
        path=(base if n=='idle-breath' else src)/'motions'/(n+'.motion3.json')
        doc=json.loads(path.read_text())
        curves={z['Id']:core.curve(z['Segments']) for z in doc['Curves'] if z['Target']=='Parameter'}
        dur=doc['Meta']['Duration']
        refs=references(n)
        assert abs(max(refs)-dur)<1e-6
        folder=out/n
        folder.mkdir(parents=True,exist_ok=True)
        times={round(i/60,7):i for i in range(int(dur*60)+1)}
        for t in refs:times.setdefault(t,None)
        data=[]
        for i,(t,f) in enumerate(sorted(times.items())):
            if t in refs:
                shutil.copyfile(refs[t],folder/f'r{i}.png')
            data.append([t,f,refs[t].name if t in refs else ''])
            p=folder/f'm{i}.png'
            if not p.exists():
                im=core.draw(model,{k:fn(t) for k,fn in curves.items()},(1024,1536),(512,768),512)
                assert im.mode=='RGBA' and im.getpixel((0,0))[-1]==0
                core.cv2.imwrite(str(p),core.cv2.cvtColor(np.asarray(im),core.cv2.COLOR_RGBA2BGRA),[core.cv2.IMWRITE_PNG_COMPRESSION,1])
        (folder/'frames.json').write_text(json.dumps(data))
        print(n,len(data),len(refs),flush=True)
    for r in json.loads((base/'animated-refs-v3/fit.json').read_text())['samples']:
        n,t=r['motion'],r['motionSec']
        if n not in list(names)[int(sys.argv[4])::2]:continue
        folder=out/n
        data=json.loads((folder/'frames.json').read_text())
        p=base/'animated-refs-v2-pose-inbetweens/poses'/("%.2fs.png"%r['videoSec'])
        if any(a[2]==p.name for a in data):continue
        curves={z['Id']:core.curve(z['Segments']) for z in json.loads((src/'motions'/(n+'.motion3.json')).read_text())['Curves'] if z['Target']=='Parameter'}
        i=len(data)
        shutil.copyfile(p,folder/f'r{i}.png')
        core.draw(model,{k:fn(t) for k,fn in curves.items()},(1024,1536),(512,768),512).save(folder/f'm{i}.png')
        data.append([t,None,p.name])
        (folder/'frames.json').write_text(json.dumps(data))
