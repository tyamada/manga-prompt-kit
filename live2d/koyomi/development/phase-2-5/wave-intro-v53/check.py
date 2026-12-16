import json,sys,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
src,out,adapter=map(Path,sys.argv[1:4])
sys.path.insert(0,str(adapter.parent))
import check_core as core
dst=out/'実行モデル'
assert next(src.glob('*.moc3')).read_bytes()==next(dst.glob('*.moc3')).read_bytes()
for pattern in ['textures/*','expressions/*','motions/*']:
    for f in src.glob(pattern):
        if f.name not in ('introduction.motion3.json','wave.motion3.json'):
            assert f.read_bytes()==(dst/f.relative_to(src)).read_bytes()
m=core.Model(dst)
def motion(base,name):
    doc=json.loads((base/'motions'/(name+'.motion3.json')).read_text())
    return {c['Id']:core.curve(c['Segments']) for c in doc['Curves']}
def pose(c,t):return {k:f(t) for k,f in c.items()}
def draw(c,t):return m.draw(pose(c,t),(440,760),(405,575),512)
stats={}
for name in ['wave','introduction']:
    a,b=[motion(d,name) for d in [src,dst]]
    def clock(t):return .18+t*2.55/2.46 if name=='introduction' else t
    # Compare the centroid of the visible hand mesh to the drawing in canvas pixels.
    targets=[]
    artdir=Path(__file__).resolve().parent.parent/'wave-midpoints-v2'
    boxes=[(307,656,416,758),(368,449,477,574),(321,306,452,446),(240,265,393,400),
           (350,322,487,471),(162,586,314,664),(162,674,268,796),(274,751,342,880)]
    for t,art,box in zip([.22,.36,.56,.82,1.1325,1.4975,1.7975,2.0325],sorted(artdir.glob('wave-*.png')),boxes,strict=True):
        im=np.asarray(Image.open(art).crop(box)).astype(float)
        skin=(im[:,:,3]>128)&(im[:,:,1]>130)&(im[:,:,0]-im[:,:,1]<86)&(im[:,:,0]>195)
        target=np.array(np.where(skin)[::-1]).mean(1)+box[:2]
        distances=[]
        for c in (a,b):
            g=m.update(pose(c,clock(t)))
            hand=next(k for j,k in enumerate(m.names) if k.startswith(('HandR','WaveReturnArt')) and m.opac[j]>.99)
            pt=g[hand].mean(0)*[512,-512]+[512,768]
            distances.append(round(float(np.linalg.norm(pt-target)),2))
        assert not np.array_equal(draw(a,clock(t)),draw(b,clock(t)))
        targets.append(dict(art=art.name,seconds=round(clock(t),6),distancePx=distances))
    stats[name+'Targets']=targets
    print(name,np.array([r['distancePx'] for r in targets]).T,flush=True)
    for t in [0,.15,.29,.43,.69,.95,1.315,1.68,1.915,2.15,2.46]:
        assert np.array_equal(draw(a,clock(t)),draw(b,clock(t))),(name,t)
    if name=='introduction':
        for t in np.arange(2.73,9.55,1/120):assert pose(a,t)==pose(b,t)
    for label,c in [('v52',a),('v53',b)]:
        points=[]
        for t in np.arange(0,2.46,1/120):
            g=m.update(pose(c,clock(t)))
            hands=[n for j,n in enumerate(m.names) if n.startswith(('HandR','WaveReturnArt')) and m.opac[j]>.99]
            assert len(hands)==1,(t,hands)
            points.append(g[hands[0]].mean(0)*[512,-512])
        speed=np.linalg.norm(np.diff(points,axis=0),axis=1)
        stats[name+label]=[round(float(speed.max()),2),round(float(speed.argmax()/120),4)]
        print(name,label,stats[name+label],flush=True)
board=Image.new('RGB',(8*320,3*680),'#faf4ee')
for i,(art,t) in enumerate(zip(sorted((Path(__file__).resolve().parent.parent/'wave-midpoints-v2').glob('wave-*.png')),[.22,.36,.56,.82,1.1325,1.4975,1.7975,2.0325])):
    im=Image.open(art).crop((150,220,470,900))
    board.paste(im,(320*i,0),im)
    for j,c in enumerate([a,b]):board.paste(draw(c,clock(t)).crop((43,27,363,707)),(320*i,680*(j+1)))
board.resize((1280,1020)).save(out/'comparison.png')
(out/'metrics.json').write_text(json.dumps(stats,indent=2)+'\n')
if 'video' in sys.argv[4:]:
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','880x800','-r','60','-i','-','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',str(out/'wave.mp4')],stdin=subprocess.PIPE)
    for i in range(166):
        frame=Image.new('RGB',(880,800),'#faf4ee')
        for j,c in enumerate([a,b]):
            frame.paste(draw(c,i/60),(440*j,40))
            ImageDraw.Draw(frame).text((440*j+14,6),f'v{52+j}    {i/60:.3f} s',fill='#412b35',font_size=22)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
for name in ('wave','introduction'):
    c=motion(dst,name)
    for wave_time in (.98,1.31):
        t=wave_time if name=='wave' else .18+wave_time*2.55/2.46
        q=pose(c,t)
        frames=[np.asarray(m.draw(q|{'ParamRigWaveFrontR':v},(440,760),(405,575),512)).astype(int) for v in (0,1)]
        print(name,wave_time,'front switch pixels',np.count_nonzero(np.max(abs(frames[1]-frames[0]),2)>5))
    doc=json.loads((dst/'motions'/(name+'.motion3.json')).read_text())
    segments=0
    for curve in doc['Curves']:
        seq=curve['Segments']
        assert set(seq[2::3]) <= {0,2,3}
        assert min(np.diff(seq[::3]))>0
        segments+=len(seq[2::3])
    assert segments==doc['Meta']['TotalSegmentCount']
    assert segments+len(doc['Curves'])==doc['Meta']['TotalPointCount']
    err=np.array([r['distancePx'] for r in stats[name+'Targets']])
    assert (err[:,1]<err[:,0]).all()
    print(name,'mean distances',err.mean(0))
spec=json.loads(next(dst.glob('*.model3.json')).read_text())['FileReferences']
for filename in [spec['Moc'],spec['DisplayInfo'],*spec['Textures'],*(e['File'] for e in spec['Expressions']),*(m['File'] for g in spec['Motions'].values() for m in g)]:
    assert (dst/filename).is_file(),filename
assert (dst/json.loads(next(dst.glob('*.vtube.json')).read_text())['FileReferences']['Model']).is_file()
