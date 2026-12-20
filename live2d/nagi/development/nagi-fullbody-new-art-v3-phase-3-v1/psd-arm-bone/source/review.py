from render import *
import json,zipfile
from PIL import ImageDraw,ImageFont
out=Path(__file__).resolve().parents[1]
run=out/'runtime'
p=out/'preview'
name='nagi-phase3-v1-arm-bone'
def read(f):return json.loads(f.read_text('utf8'))
vt=read(run/(name+'.vtube.json'))
model=read(run/(name+'.model3.json'))['FileReferences']
for f in [model['Moc'],*model['Textures']]:
    assert (w/f).read_bytes()==(run/f).read_bytes()
for key in vt['Hotkeys']:
    if key['File']:assert (run/key['Folder']/key['File']).is_file()
with zipfile.ZipFile(out/(name+'-VTS.zip')) as z:assert z.testzip() is None
limits={'Param'+s[0]:list(map(float,s[1:])) for s in map(str.split,(w/'parameters.txt').read_text().splitlines())}
attrs=list(limits)
rest=np.array([r[2] for r in limits.values()])
def motion(file):
    m=read(run/file)
    n=round(m['Meta']['Duration']*30)+1
    a=np.tile(rest,(n,1))
    for curve in m['Curves']:
        k=curve['Id'];seg=curve['Segments']
        assert len(seg)==3*n-1 and set(seg[2::3])=={0}
        assert np.allclose(np.arange(n)/30,seg[0::3],atol=1e-7)
        a[:,attrs.index(k)]=seg[1::3]
    assert np.allclose(a[0],rest) and np.allclose(a[-1],rest)
    return a
takes={k:motion(v[0]['File']) for k,v in model['Motions'].items()}
seq=takes.pop('全6動作')
assert len(seq)==567
for start,take in zip([15,105,198,287,398,504],takes.values()):
    visible=[i for i in range(len(attrs)) if attrs[i]!='ParamBreath']
    assert np.allclose(take[:,visible],seq[start:start+len(take),visible])
ex=[]
for f in model['Expressions']:
    a=rest.copy()
    for key in read(run/f['File'])['Parameters']:a[attrs.index(key['Id'])]=key['Value']
    ex.append(a)
def batch(a):
    return render([k[5:] for k in attrs],a)
def save(img,n):Image.fromarray(img).save(p/n,quality=96,subsampling=0)
faces=batch(ex)
save(np.vstack([np.hstack(row[:,25:240,210:430]) for row in np.split(faces,2)]),'expressions.png')
assert len(set(f.tobytes() for f in faces))==6
labels=['待機','手を振る','説明','お礼','左右の重心移動','顔の左右往復','口の開閉']
indices=[0,47,140,236,356,423,535]
board=[]
tests=[]
for title,a in takes.items():
    fr=batch(a)
    assert np.array_equal(fr[0],fr[-1])
    diffs=np.abs(np.diff(fr.astype(np.int16),axis=0)).mean((1,2,3))
    assert diffs.max()>.001
    tests.append(dict(name=title,frames=len(a),peak_step_frame=int(diffs.argmax()+1),peak_mean_rgb_step=round(float(diffs.max()),4),returned=True))
(p/'checks.json').write_text(json.dumps(tests,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
ff=sys.argv[3]
font=ImageFont.truetype('meiryob.ttc',28)
small=ImageFont.truetype('meiryo.ttc',18)
dark='#1f2136'
enc=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-s','1200x1104','-r','30','-pix_fmt','rgb24','-i','-','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(p/'psd.mp4')],stdin=sp.PIPE)
for start in range(0,len(seq),90):
    for j,fr in enumerate(batch(seq[start:start+90])):
        i=start+j
        if i in indices:board.append(fr)
        assert fr[:,0:3,1].min()>180 and fr[:,637:640,1].min()>180,i
        k=sum(i>=n for n in [15,105,198,287,398,504])
        im=Image.new('RGB',(1200,1104),dark)
        draw=ImageDraw.Draw(im)
        im.paste(Image.fromarray(fr),(0,80))
        x,y=[(180,10),(38,112),(90,112),(180,120),(180,118),(180,10),(180,10)][k]
        im.paste(Image.fromarray(fr[y:y+512,x:x+280]).resize((560,1024),Image.Resampling.LANCZOS),(640,80))
        draw.text((24,38),'瀬尾凪    /    フェーズ3 v1    /    3Dボーン',font=font,anchor='lm',fill='white')
        draw.text((664,38),labels[k],font=font,anchor='lm',fill='#a2eae0')
        draw.text((1175,39),f'{i/30:05.2f} s',font=small,anchor='rm',fill='white')
        draw.line((0,76,1199*i/566,76),fill='#89daca',width=4)
        enc.stdin.write(im.tobytes())
enc.stdin.close();assert enc.wait()==0
sp.run([ff,'-v','error','-xerror','-i',str(p/'psd.mp4'),'-f','null','-'],check=True)
Image.fromarray(np.hstack(board)).resize((2240,512),Image.Resampling.LANCZOS).save(p/'actions.png')
print(tests)
