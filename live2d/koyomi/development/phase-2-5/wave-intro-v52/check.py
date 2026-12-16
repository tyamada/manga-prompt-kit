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
    for t in [0,.15,.43,.95,1.68,2.15,2.46]:
        assert np.array_equal(draw(a,clock(t)),draw(b,clock(t))),(name,t)
    if name=='introduction':
        for t in np.arange(2.73,9.55,1/120):assert pose(a,t)==pose(b,t)
    for label,c in [('v51',a),('v52',b)]:
        points=[]
        for t in np.arange(0,2.46,1/120):
            g=m.update(pose(c,clock(t)))
            hands=[n for j,n in enumerate(m.names) if n.startswith(('HandR','WaveReturnArt')) and m.opac[j]>.99]
            assert len(hands)==1,(t,hands)
            points.append(g[hands[0]].mean(0)*[512,-512])
        speed=np.linalg.norm(np.diff(points,axis=0),axis=1)
        stats[name+label]=[round(float(speed.max()),2),round(float(speed.argmax()/120),4)]
        print(name,label,stats[name+label],flush=True)
board=Image.new('RGB',(4*320,3*680),'#faf4ee')
for i,(art,t) in enumerate(zip(sorted((Path(__file__).resolve().parent.parent/'wave-midpoints-v1').glob('wave-*.png')),[.29,.69,1.315,1.915])):
    im=Image.open(art).crop((150,220,470,900))
    board.paste(im,(320*i,0),im)
    for j,c in enumerate([a,b]):board.paste(draw(c,clock(t)).crop((43,27,363,707)),(320*i,680*(j+1)))
board.resize((768,1224)).save(out/'comparison.png')
(out/'metrics.json').write_text(json.dumps(stats,indent=2)+'\n')
if 'video' in sys.argv[4:]:
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','880x800','-r','60','-i','-','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',str(out/'wave.mp4')],stdin=subprocess.PIPE)
    for i in range(166):
        frame=Image.new('RGB',(880,800),'#faf4ee')
        for j,c in enumerate([a,b]):
            frame.paste(draw(c,i/60),(440*j,40))
            ImageDraw.Draw(frame).text((440*j+14,6),f'v{51+j}    {i/60:.3f} s',fill='#412b35',font_size=22)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
