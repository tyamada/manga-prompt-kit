from build import *
from PIL import ImageDraw
import subprocess
dst=out/'実行モデル'
models=[core.Model(d) for d in [src,dst]]
assert next(src.glob('*.moc3')).read_bytes()==next(dst.glob('*.moc3')).read_bytes()
for path in [*src.glob('expressions/*'),*src.glob('motions/*')]:
    if path.name not in ['point.motion3.json','introduction.motion3.json']:
        assert path.read_bytes()==(dst/path.relative_to(src)).read_bytes()
spec=json.loads(next(dst.glob('*.model3.json')).read_text())['FileReferences']
for filename in [spec['Moc'],spec['DisplayInfo'],*spec['Textures'],*(e['File'] for e in spec['Expressions']),*(m['File'] for g in spec['Motions'].values() for m in g)]:
    assert (dst/filename).is_file(),filename
assert (dst/json.loads(next(dst.glob('*.vtube.json')).read_text())['FileReferences']['Model']).is_file()
stats={}
def draw(m,c,t):return m.draw(pose(c,t),(400,760),(370,580),512)
for name,anchors in clocks.items():
    curves=[motion(d,name) for d in [src,dst]]
    doc=json.loads((dst/'motions'/(name+'.motion3.json')).read_text())
    count=0
    for z in doc['Curves']:
        s=z['Segments']
        assert set(s[2::3])<={0,2,3} and min(np.diff(s[::3]))>0
        count+=len(s[2::3])
    assert count==doc['Meta']['TotalSegmentCount'] and count+len(curves[0])==doc['Meta']['TotalPointCount']
    records=[]
    pairs=list(zip(models,curves))
    for t,r in zip(timeline(name),rows):
        if r['kind']=='source':
            assert np.array_equal(*[draw(m,c,t) for m,c in pairs]),(name,t)
            continue
        assert not np.array_equal(*[draw(m,c,t) for m,c in pairs]),(name,t)
        goal=target(r)[0]
        points=[]
        for m,c in pairs:
            j,p,st,box,mask=cell(m,c,t)
            g=m.update(pose(c,t))
            if m.names[j]=='HandR':
                uv=m.meshes[j][1]
                scale=np.linalg.lstsq(np.c_[uv,np.ones(len(uv))],g['HandR']*[512,-512]+[512,768],rcond=None)[0]
                p=np.r_[np.array(np.where(mask)[::-1]).mean(1)+box[:2],1]@scale
            points.append(p)
        dist=np.linalg.norm(np.array(points)-goal,axis=1)
        records.append(dict(file=r['file'],time=round(t,7),mesh=m.names[j],px=dist.round(3).tolist(),target=goal.round(2).tolist(),positions=np.round(points,2).tolist()))
    e=np.array([r['px'] for r in records])
    print(name,'mean',e.mean(0),'better',sum(e[:,1]<e[:,0]),'unchanged/worse',[(r['file'],r['px']) for r in records if r['px'][0]<=r['px'][1]],flush=True)
    assert (e[:,1]<e[:,0]).all()
    travel=[]
    for m,c in pairs:
        pts=[]
        for i in range(round(anchors[0]*120),round(anchors[-1]*120)+1):
            j,p,st,box,mask=cell(m,c,i/120)
            if i%2==0:pts.append(p)
        delta=np.linalg.norm(np.diff(pts,axis=0),axis=1)
        travel.append([round(float(delta.max()),2),round(float(delta.sum()),2)])
    print('travel',travel,flush=True)
    stats[name]=dict(anchors=anchors,records=records,travel60=travel)
    if name=='introduction':
        for t in np.arange(0,doc['Meta']['Duration'],1/120):
            if t<2.73 or t>5.2:
                assert pose(curves[0],t)==pose(curves[1],t)
        for t in [0,1.4,2.7,5.25,5.4,5.95,6,6.017,6.9,6.95,7.117,7.433,8.5]:
            assert np.array_equal(*[draw(m,c,t) for m,c in pairs]),t
    if 'video' in sys.argv:
        proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','800x800','-r','60','-i','-','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart',str(out/(name+'.mp4'))],stdin=subprocess.PIPE)
        for i in range(int(anchors[0]*60),round(anchors[-1]*60)+1):
            frame=Image.new('RGB',(800,800),'#faf4ee')
            for k,(m,c) in enumerate(pairs):
                frame.paste(draw(m,c,i/60),(400*k,40))
                ImageDraw.Draw(frame).text((400*k+12,7),f'v{54+k}     {i/60:.3f} s',fill='#412b35',font_size=22)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        assert proc.wait()==0
(out/'metrics.json').write_text(json.dumps(stats,indent=2)+'\n')
