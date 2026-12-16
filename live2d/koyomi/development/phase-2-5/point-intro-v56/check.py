from build import *
import inspect,textwrap
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'v55-art-review'))
from measure import outer,hand
from PIL import ImageDraw
import subprocess
dst=out/'実行モデル'
models=[core.Model(d) for d in (src,dst)]
code=textwrap.dedent(inspect.getsource(core.Model.draw)).replace('(250,244,238)','(0,0,0,0)').replace('return frame.convert("RGB")','return frame')
exec(code,vars(core))
def draw(m,c,t):
    return core.draw(m,pose(c,t),(1024,1536),(512,768),512)
def stats(im):
    a=np.asarray(im)[:,:,[2,1,0,3]]
    return hand(a)+outer(a)[8:]
def joint(a):
    pt,st,mask=skin(a)
    _,labels,regions,_=cv2.connectedComponentsWithStats((a[:,:,3]>=128).astype('uint8'))
    key=np.argmax(regions[1:,-1])+1
    return round(100*float(np.mean(labels[mask]==key)),3),sum(int(u) for j,u in enumerate(regions[:,-1]) if j and j!=key and u>=10)
report={}
for glob in ['motions/*','expressions/*','LICENSE.md']:
    for f in src.glob(glob):
        assert f.read_bytes()==(dst/f.relative_to(src)).read_bytes()
assert next(src.glob('*.moc3')).read_bytes()==next(dst.glob('*.moc3')).read_bytes()
spec=json.loads(next(dst.glob('*.model3.json')).read_text())['FileReferences']
for f in [spec['Moc'],spec['DisplayInfo'],*spec['Textures'],*(v['File'] for v in spec['Expressions']),*(v['File'] for group in spec['Motions'].values() for v in group)]:
    assert (dst/f).is_file()
assert (dst/json.loads(next(dst.glob('*.vtube.json')).read_text())['FileReferences']['Model']).is_file()
dirty={}
for i,n in enumerate(models[0].names):
    tex,uv,_=models[0].meshes[i]
    x,y=np.rint(uv.min(0)+.5).astype(int)
    w,h=np.rint(np.ptp(uv,axis=0)).astype(int)
    a,b=[m.meshes[i][0][y:y+h,x:x+w] for m in models]
    if not np.array_equal(a,b):
        assert n.startswith(('KoyomiPointRise','PointArmArt')),n
        dirty[n]=[joint(a),joint(b)]
for key in rig:
    j=mesh(models[1],key)[0]
    assert dirty[models[1].names[j]][1]==(100.,0),key
report['changed']=dirty
print('changed',len(dirty),flush=True)
def panel(m,c,t):
    return m.draw(pose(c,t),(400,608),(340,480),512)
art=Path(__file__).resolve().parent.parent/'point-midpoints-v1'
board=Image.new('RGB',(3*324,4*370),'#faf4ee')
for k,(n,t,label,top) in enumerate([('point',.2558824,'09.750',385),('point',1.821,'13.300',470),('introduction',4.6583333,'13.300',460),('introduction',4.7,'13.400',470)]):
    c=motion(src,n)
    r=Image.open(art/f'point-{label}.png')
    ims=[r]+[draw(m,c,t) for m in models]
    for j,im in enumerate(ims):
        x,y=j*324,k*370
        im=im.crop((190,top,514,top+334))
        board.paste(im,(x,y+34),im)
        title=f'Art  {label}s' if not j else f'v{54+j}   {n}   {t:.3f}s'
        ImageDraw.Draw(board).text((x+10,y+5),title,fill='#332535',font_size=20)
board.save(out/'comparison.jpg',quality=96)
for n,start,end in [('point',0,148),('introduction',158,317)]:
    c=motion(src,n)
    for t in ([0,.15,.45,.92,1.68,2.15,2.46] if n=='point' else [0,.5,1.35,2.73,3.6,4,5.2,5.95,6,6.017,6.9,6.95,7.117,7.433,8.5,9.55]):
        assert np.array_equal(*[panel(m,c,t) for m in models]),(n,t)
    changes=[]
    coords=[]
    seen=set()
    for f in range(start*2,end*2):
        t=f/120
        if t>(2.46 if n=='point' else 5.2) or t<(0 if n=='point' else 2.73):continue
        a,b=[cell(m,c,t) for m in models]
        assert a[0]==b[0]
        if f%2==0:coords.append([a[1],b[1]])
        if models[0].names[a[0]] in dirty:seen.add(models[0].names[a[0]])
    speed=np.linalg.norm(np.diff(coords,axis=0),axis=2)
    measures={}
    for t in ([.2558824,.2911765,1.774,1.8,1.821,1.868] if n=='point' else [4.6583333,4.6666667,4.6833333,4.7]):
        measures[str(t)]=[stats(draw(m,c,t)) for m in models]
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','800x648','-r','60','-i','-','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart',str(out/(n+'.mp4'))],stdin=subprocess.PIPE)
    for f in range(start,end):
        t=f/60
        pair=[panel(m,c,t) for m in models]
        if not np.array_equal(*pair):changes.append(f)
        frame=Image.new('RGB',(800,648),'#faf4ee')
        for j,im in enumerate(pair):
            frame.paste(im,(400*j,40))
            ImageDraw.Draw(frame).text((400*j+16,6),f'v{55+j}     {t:.3f} s',fill='#332535',font_size=23)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    assert p.wait()==0
    report[n]=dict(changedFrames=changes,visible=sorted(seen),maxHandStep=speed.max(0).round(3).tolist(),measurements=measures)
    print(n,len(changes),speed.max(0),flush=True)
(out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
